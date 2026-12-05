"""Public TESS light-curve data interface, local cache, checksums, and controls.

Network access is isolated to :func:`fetch_tess_light_curve` and occurs only
when explicitly requested with ``allow_network=True``. Importing this module
never touches the network.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

import numpy as np

from silent_errors_tess.config import FluxColumn, TargetSpec


@dataclass(frozen=True)
class LightCurveData:
    """In-memory representation of a pinned light curve."""

    target_id: str
    time: np.ndarray
    flux: np.ndarray
    flux_err: np.ndarray | None = None
    quality: np.ndarray | None = None
    flux_column: FluxColumn = "PDCSAP"
    sector: int | None = None
    author: str | None = None
    exptime: float | None = None
    source_path: str | None = None
    sha256: str | None = None
    mast_product_id: str | None = None
    exclusive_access_expired: bool | None = None
    exclusive_access_field: str | None = None


def sha256_bytes(data: bytes) -> str:
    """Return the hex SHA-256 digest of ``data``."""
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: str | Path) -> str:
    """Return the hex SHA-256 digest of a local file."""
    h = hashlib.sha256()
    with Path(path).open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def save_light_curve_npz(lc: LightCurveData, path: str | Path) -> tuple[Path, str]:
    """Save a light curve offline as ``.npz`` plus a JSON metadata sidecar.

    Returns ``(npz_path, sha256)``.
    """
    npz_path = Path(path)
    if npz_path.suffix != ".npz":
        npz_path = npz_path.with_suffix(".npz")
    npz_path.parent.mkdir(parents=True, exist_ok=True)

    arrays: dict[str, np.ndarray] = {
        "time": np.asarray(lc.time, dtype=float),
        "flux": np.asarray(lc.flux, dtype=float),
    }
    if lc.flux_err is not None:
        arrays["flux_err"] = np.asarray(lc.flux_err, dtype=float)
    if lc.quality is not None:
        arrays["quality"] = np.asarray(lc.quality, dtype=int)

    np.savez(npz_path, **arrays)
    digest = sha256_file(npz_path)

    meta = {
        "target_id": lc.target_id,
        "flux_column": lc.flux_column,
        "sector": lc.sector,
        "author": lc.author,
        "exptime": lc.exptime,
        "sha256": digest,
        "mast_product_id": lc.mast_product_id,
        "exclusive_access_expired": lc.exclusive_access_expired,
        "exclusive_access_field": lc.exclusive_access_field,
    }
    meta_path = npz_path.with_suffix(".json")
    with meta_path.open("w", encoding="utf-8") as fh:
        json.dump(meta, fh, indent=2, sort_keys=True)
        fh.write("\n")

    return npz_path, digest


def load_light_curve_npz(
    path: str | Path,
    *,
    expected_sha256: str | None = None,
) -> LightCurveData:
    """Load a locally cached ``.npz`` light curve offline, verifying SHA-256."""
    npz_path = Path(path)
    digest = sha256_file(npz_path)
    if expected_sha256 is not None and digest != expected_sha256:
        raise ValueError(
            f"Checksum mismatch for {npz_path}: expected {expected_sha256}, got {digest}."
        )

    meta_path = npz_path.with_suffix(".json")
    meta: dict[str, Any] = {}
    if meta_path.exists():
        with meta_path.open("r", encoding="utf-8") as fh:
            meta = json.load(fh)

    with np.load(npz_path) as data:
        time = np.asarray(data["time"], dtype=float)
        flux = np.asarray(data["flux"], dtype=float)
        flux_err = (
            np.asarray(data["flux_err"], dtype=float) if "flux_err" in data else None
        )
        quality = (
            np.asarray(data["quality"], dtype=int) if "quality" in data else None
        )

    return LightCurveData(
        target_id=str(meta.get("target_id", npz_path.stem)),
        time=time,
        flux=flux,
        flux_err=flux_err,
        quality=quality,
        flux_column=meta.get("flux_column", "PDCSAP"),
        sector=meta.get("sector"),
        author=meta.get("author"),
        exptime=meta.get("exptime"),
        source_path=str(npz_path),
        sha256=digest,
        mast_product_id=meta.get("mast_product_id"),
        exclusive_access_expired=meta.get("exclusive_access_expired"),
        exclusive_access_field=meta.get("exclusive_access_field"),
    )


def _check_exclusive_access(
    search_row: Any,
    field_name: str | None,
) -> tuple[bool | None, str | None]:
    """Inspect MAST search metadata for exclusive-access expiration.

    Returns ``(expired_bool_or_none, field_used)``. Ambiguous records return
    ``(None, field_used)`` so callers can exclude them under the protocol rule.
    """
    candidates = [field_name] if field_name else [
        "dataRights",
        "data_rights",
        "proprietary_end",
        "release_date",
    ]
    table = getattr(search_row, "table", None)
    if table is None or len(table) == 0:
        return None, field_name

    row = table[0]
    colnames = set(table.colnames)
    for col in candidates:
        if col and col in colnames:
            val = row[col]
            text = str(val).strip().upper()
            if text in {"PUBLIC", "EXPIRED", "TRUE"}:
                return True, col
            if text in {"EXCLUSIVE_ACCESS", "RESTRICTED", "PROPRIETARY", "FALSE"}:
                return False, col
            # Attempt ISO date comparison against current UTC time
            try:
                dt = datetime.fromisoformat(str(val).replace("Z", "+00:00"))
                if dt.tzinfo is None:
                    dt = dt.replace(tzinfo=timezone.utc)
                return dt <= datetime.now(timezone.utc), col
            except ValueError:
                return None, col
    return None, field_name


def fetch_tess_light_curve(
    target: TargetSpec,
    cache_dir: str | Path,
    *,
    allow_network: bool = False,
    require_exclusive_access_check: bool = True,
    search_fn: Callable[..., Any] | None = None,
) -> LightCurveData:
    """Download a pinned public TESS light curve via Lightkurve/MAST.

    Parameters
    ----------
    target:
        Pinned target specification (TIC ID, sector, author, exptime, flux_column).
    cache_dir:
        Local directory for downloaded files and metadata sidecars.
    allow_network:
        Must be ``True`` to permit network calls. Defaults to ``False``.
    require_exclusive_access_check:
        If ``True`` (protocol default), exclude any product whose exclusive-access
        expiration cannot be positively confirmed.
    search_fn:
        Optional callable overriding ``lightkurve.search_lightcurve`` (used in
        offline unit tests).
    """
    cache_path = Path(cache_dir)
    cached_npz = cache_path / f"{target.target_id}.npz"
    if cached_npz.exists():
        return load_light_curve_npz(cached_npz, expected_sha256=target.file_sha256)

    if not allow_network:
        raise RuntimeError(
            f"Network access is disabled and {cached_npz} is not cached. "
            "Pass allow_network=True to fetch from MAST."
        )

    if search_fn is None:
        import lightkurve as lk  # Lazy import so offline code never loads it

        search_fn = lk.search_lightcurve

    query = target.tic_id or target.target_id
    search_kwargs: dict[str, Any] = {"mission": "TESS"}
    if target.sector is not None:
        search_kwargs["sector"] = target.sector
    if target.author is not None:
        search_kwargs["author"] = target.author
    if target.exptime is not None:
        search_kwargs["exptime"] = target.exptime

    search_result = search_fn(query, **search_kwargs)
    if search_result is None or len(search_result) == 0:
        raise LookupError(
            f"No TESS light curve found at MAST for {query} with {search_kwargs}."
        )

    expired, ea_field = _check_exclusive_access(
        search_result, target.exclusive_access_field
    )
    if require_exclusive_access_check and expired is not True:
        raise ValueError(
            f"Exclusive-access check for {target.target_id} returned {expired!r} "
            f"(field={ea_field!r}); excluded per protocol."
        )

    cache_path.mkdir(parents=True, exist_ok=True)
    flux_col_arg = "pdcsap_flux" if target.flux_column == "PDCSAP" else "sap_flux"
    lc_obj = search_result[0].download(
        download_dir=str(cache_path),
        flux_column=flux_col_arg,
    )

    time = np.asarray(lc_obj.time.value, dtype=float)
    flux = np.asarray(lc_obj.flux.value, dtype=float)
    flux_err = (
        np.asarray(lc_obj.flux_err.value, dtype=float)
        if getattr(lc_obj, "flux_err", None) is not None
        else None
    )
    quality = (
        np.asarray(lc_obj.quality.value, dtype=int)
        if getattr(lc_obj, "quality", None) is not None
        else None
    )

    meta_dict = getattr(lc_obj, "meta", {}) or {}
    raw_filename = meta_dict.get("FILENAME")
    raw_sha256: str | None = None
    if raw_filename and Path(raw_filename).exists():
        raw_sha256 = sha256_file(raw_filename)

    mast_product_id = (
        str(meta_dict.get("OBS_ID"))
        if meta_dict.get("OBS_ID") is not None
        else target.mast_product_id
    )

    lc_data = LightCurveData(
        target_id=target.target_id,
        time=time,
        flux=flux,
        flux_err=flux_err,
        quality=quality,
        flux_column=target.flux_column,
        sector=target.sector,
        author=target.author,
        exptime=target.exptime,
        source_path=str(raw_filename) if raw_filename else None,
        sha256=raw_sha256,
        mast_product_id=mast_product_id,
        exclusive_access_expired=expired,
        exclusive_access_field=ea_field,
    )
    saved_path, saved_sha = save_light_curve_npz(lc_data, cached_npz)
    return LightCurveData(
        target_id=lc_data.target_id,
        time=lc_data.time,
        flux=lc_data.flux,
        flux_err=lc_data.flux_err,
        quality=lc_data.quality,
        flux_column=lc_data.flux_column,
        sector=lc_data.sector,
        author=lc_data.author,
        exptime=lc_data.exptime,
        source_path=str(saved_path),
        sha256=saved_sha,
        mast_product_id=lc_data.mast_product_id,
        exclusive_access_expired=lc_data.exclusive_access_expired,
        exclusive_access_field=lc_data.exclusive_access_field,
    )


def make_shuffled_control(
    lc: LightCurveData,
    seed: int,
    target_id: str | None = None,
) -> LightCurveData:
    """Construct a primary false-positive control by shuffling flux against fixed times.

    Preserves the marginal flux distribution while destroying coherent periodic
    dips and correlated structure.
    """
    rng = np.random.default_rng(seed)
    perm = rng.permutation(len(lc.flux))
    shuffled_flux = np.asarray(lc.flux, dtype=float)[perm]
    shuffled_err = (
        np.asarray(lc.flux_err, dtype=float)[perm]
        if lc.flux_err is not None
        else None
    )
    return LightCurveData(
        target_id=target_id or f"{lc.target_id}_shuffled_s{seed}",
        time=np.asarray(lc.time, dtype=float).copy(),
        flux=shuffled_flux,
        flux_err=shuffled_err,
        quality=lc.quality.copy() if lc.quality is not None else None,
        flux_column=lc.flux_column,
        sector=lc.sector,
        author=lc.author,
        exptime=lc.exptime,
        mast_product_id=lc.mast_product_id,
        exclusive_access_expired=lc.exclusive_access_expired,
        exclusive_access_field=lc.exclusive_access_field,
    )


def make_sign_inverted_control(
    lc: LightCurveData,
    target_id: str | None = None,
) -> LightCurveData:
    """Construct a secondary sign-inverted control by reflecting flux about its median.

    Subtracts the finite sample median, multiplies the residual by -1, and adds
    the median back so transit dips become upward spikes.
    """
    flux = np.asarray(lc.flux, dtype=float).copy()
    finite = np.isfinite(flux)
    if np.any(finite):
        med = float(np.median(flux[finite]))
        flux[finite] = med - (flux[finite] - med)
    return LightCurveData(
        target_id=target_id or f"{lc.target_id}_signinv",
        time=np.asarray(lc.time, dtype=float).copy(),
        flux=flux,
        flux_err=lc.flux_err.copy() if lc.flux_err is not None else None,
        quality=lc.quality.copy() if lc.quality is not None else None,
        flux_column=lc.flux_column,
        sector=lc.sector,
        author=lc.author,
        exptime=lc.exptime,
        mast_product_id=lc.mast_product_id,
        exclusive_access_expired=lc.exclusive_access_expired,
        exclusive_access_field=lc.exclusive_access_field,
    )
