# WASP-18 b fixed-grid laboratory comparison · 2026-12-13

This snapshot contains independently exported Astropy reference rows and BRIK64 CLI project research rows from the same **2,000 trial periods per sector** in TESS sectors 2, 3 and 29. All six files contain numerical results, not source code or executable artifacts. The [live guide](../../TESS-LIVE-AUDIT.md) lists the original NASA TESS/SPOC FITS files, SHA-256 hashes, and the separately available v0.1.5 workflow.

From the repository root, verify the exported results without installing dependencies or downloading anything:

```bash
python3 harness/verify_tess_baseline.py
```

The script verifies the uncompressed SHA-256, compares all five fields byte for byte, and recomputes the winning grid index from the maximum power (first index if tied). Each gzip stream contains 2,000 rows of five big-endian IEEE 754 binary64 values in this order: period (days), BLS power, depth (relative flux), duration (days), epoch (BTJD). Trial indexes are zero-based. The manifest records the grid winner and the exact binary64 period in hexadecimal.

| Sector | Trials | Best trial index | Best grid period (days) | Difference from literature reference |
| --- | ---: | ---: | ---: | ---: |
| 2 | 2,000 | 67 | 0.942520952 | +92 s |
| 3 | 2,000 | 92 | 0.943315773 | +161 s |
| 29 | 2,000 | 77 | 0.940944219 | −44 s |

The deltas use 0.94145223 days from [Cortés-Zuleta et al. (2020)](https://arxiv.org/abs/2001.11112), also listed by the [NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/overview/WASP-18). That value is a comparison, not an input used to pick the winner. The sector 3 plot in the main README visualizes just that sector.

**Scope:** This command reproduces the comparison of the exported records. It does not regenerate them from FITS; the complete pre-release path is not a public CLI feature. This is fixed-grid parity on a known planet, not an improved orbital estimate, a whole-program Python-to-PCD conversion, a measurement of the study's silent-error rate, or evidence of discovery. The reference values are published measurements with uncertainty, not exact physical truth.
