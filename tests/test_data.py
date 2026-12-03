"""Tests for offline light-curve cache, checksums, mocked MAST fetch, and controls."""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest
from astropy.table import Table

from silent_errors_tess.config import TargetSpec
from silent_errors_tess.data import (
    LightCurveData,
    fetch_tess_light_curve,
    load_light_curve_npz,
    make_shuffled_control,
    make_sign_inverted_control,
    save_light_curve_npz,
)


def _sample_lc(target_id: str = "SYNTH-01") -> LightCurveData:
    t = np.linspace(0.0, 10.0, 200)
    f = np.ones_like(t)
    f[(t > 2.0) & (t < 2.2)] = 0.98
    return LightCurveData(
        target_id=target_id,
        time=t,
        flux=f,
        flux_err=np.full_like(t, 1e-4),
        quality=np.zeros(len(t), dtype=int),
        flux_column="PDCSAP",
        sector=1,
        author="SPOC",
        exptime=120.0,
    )


def test_save_load_npz_and_checksum_verification(tmp_path: Path) -> None:
    lc = _sample_lc()
    npz_path, digest = save_light_curve_npz(lc, tmp_path / "lc.npz")
    loaded = load_light_curve_npz(npz_path, expected_sha256=digest)
    assert loaded.target_id == lc.target_id
    assert np.allclose(loaded.time, lc.time)
    assert np.allclose(loaded.flux, lc.flux)
    assert loaded.sha256 == digest

    with pytest.raises(ValueError, match="Checksum mismatch"):
        load_light_curve_npz(npz_path, expected_sha256="0" * 64)


def test_fetch_blocks_network_by_default(tmp_path: Path) -> None:
    target = TargetSpec(target_id="TIC-TEST", role="held_out", tic_id="TIC 999")
    with pytest.raises(RuntimeError, match="Network access is disabled"):
        fetch_tess_light_curve(target, tmp_path, allow_network=False)


def test_fetch_with_mocked_lightkurve_and_exclusive_access(tmp_path: Path) -> None:
    recorded_calls: list[dict[str, object]] = []

    class _FakeLC:
        def __init__(self, fits_path: Path) -> None:
            self.time = SimpleNamespace(value=np.linspace(0.0, 5.0, 50))
            self.flux = SimpleNamespace(value=np.ones(50))
            self.flux_err = SimpleNamespace(value=np.full(50, 1e-3))
            self.quality = SimpleNamespace(value=np.zeros(50, dtype=int))
            self.meta = {"FILENAME": str(fits_path), "OBS_ID": "tess-s0001-obs"}

    class _FakeSearchRow:
        def __init__(self, rights: str, fits_path: Path) -> None:
            self.table = Table({"dataRights": [rights]})
            self._fits_path = fits_path

        def __len__(self) -> int:
            return 1

        def __getitem__(self, idx: int) -> "_FakeSearchRow":
            return self

        def download(self, download_dir: str, flux_column: str) -> _FakeLC:
            recorded_calls.append({"download_dir": download_dir, "flux_column": flux_column})
            self._fits_path.write_bytes(b"FAKE-FITS-CONTENT")
            return _FakeLC(self._fits_path)

    fits_file = tmp_path / "fake.fits"

    def _mock_search_public(query: str, **kwargs: object) -> _FakeSearchRow:
        recorded_calls.append({"query": query, **kwargs})
        return _FakeSearchRow("PUBLIC", fits_file)

    target = TargetSpec(
        target_id="TESS-PUB-01",
        role="held_out",
        tic_id="TIC 424242",
        sector=1,
        author="SPOC",
        exptime=120.0,
        flux_column="PDCSAP",
    )
    lc = fetch_tess_light_curve(
        target,
        tmp_path / "cache",
        allow_network=True,
        search_fn=_mock_search_public,
    )
    assert lc.target_id == "TESS-PUB-01"
    assert lc.sha256 is not None
    assert lc.exclusive_access_expired is True
    assert lc.exclusive_access_field == "dataRights"
    assert recorded_calls[0]["sector"] == 1
    assert recorded_calls[1]["flux_column"] == "pdcsap_flux"

    # Subsequent call hits local cache even with allow_network=False
    cached = fetch_tess_light_curve(target, tmp_path / "cache", allow_network=False)
    assert cached.sha256 == lc.sha256

    # Restricted exclusive-access product is excluded
    def _mock_search_restricted(query: str, **kwargs: object) -> _FakeSearchRow:
        return _FakeSearchRow("EXCLUSIVE_ACCESS", fits_file)

    target_priv = TargetSpec(target_id="TESS-PRIV-01", role="held_out", tic_id="TIC 1")
    with pytest.raises(ValueError, match="Exclusive-access check"):
        fetch_tess_light_curve(
            target_priv,
            tmp_path / "cache",
            allow_network=True,
            search_fn=_mock_search_restricted,
        )


def test_shuffled_and_sign_inverted_controls() -> None:
    lc = _sample_lc()
    shuf1 = make_shuffled_control(lc, seed=123)
    shuf2 = make_shuffled_control(lc, seed=123)
    assert np.array_equal(shuf1.time, lc.time)
    assert np.array_equal(shuf1.flux, shuf2.flux)
    assert not np.array_equal(shuf1.flux, lc.flux)
    assert np.allclose(np.sort(shuf1.flux), np.sort(lc.flux))

    inv = make_sign_inverted_control(lc)
    assert np.array_equal(inv.time, lc.time)
    # Dips (0.98) around median 1.0 become upward spikes (1.02)
    assert np.isclose(np.max(inv.flux), 1.02)
    assert np.isclose(np.min(inv.flux), 1.0)
