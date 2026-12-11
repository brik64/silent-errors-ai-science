# Live audit: TESS light curves and two tracks

Use the publicly signed [BRIK64 CLI v0.1.5](https://github.com/brik64/brik64/releases/tag/v0.1.5), Node.js 24 or newer, and the [public agent audit guide](https://brik64.tech/agents/audit.md). The entry prompt is `Audit my project with brik64.tech`. The maintained science instructions are in [brik64-science](https://github.com/brik64/skills/tree/main/skills/brik64-science). The frozen v0.1.4 seed remains historical.

For a real-data run, use these three **public TESS Science Processing Operations Center light-curve FITS files for WASP-18 (TIC 100100827)** rather than silently accepting a generated fixture. Download from the MAST archive, verify the exact SHA-256, and retain the files outside tracked source. Record sector, file checksum, whether PDCSAP or SAP was used, and the runner configuration. Run the Python analysis on those observations. For the PCD track, feed the same measurements into the bounded decision cases and record the CLI receipts separately. In v0.1.5 the PCD validator does not read FITS or independently estimate the orbital period. If a link in this chain cannot be run, report that gap rather than substituting synthetic data or claiming the whole pipeline was validated.

| Sector | TESS light curve | SHA-256 |
| --- | --- | --- |
| 2 | [tess2018234235059-s0002-0000000100100827-0121-s_lc.fits](https://mast.stsci.edu/api/v0.1/Download/file/?uri=mast:TESS/product/tess2018234235059-s0002-0000000100100827-0121-s_lc.fits) | `9e83d10406a7ee0274409cd19f39857abbadfbe907e0a1f033d18c00136b0c7b` |
| 3 | [tess2018263035959-s0003-0000000100100827-0123-s_lc.fits](https://mast.stsci.edu/api/v0.1/Download/file/?uri=mast:TESS/product/tess2018263035959-s0003-0000000100100827-0123-s_lc.fits) | `ac1282526edb41a2dc6a05da9f486f2d44554258be5e056b3012729467a3a15d` |
| 29 | [tess2020238165205-s0029-0000000100100827-0193-s_lc.fits](https://mast.stsci.edu/api/v0.1/Download/file/?uri=mast:TESS/product/tess2020238165205-s0029-0000000100100827-0193-s_lc.fits) | `c89434e50db863e589c9321cf29c93e449ef1526f1a9db19552446b721fd0949` |


Compare derived periods only against a documented independent reference. The literature value is a comparison, never an input or a replacement for a fit. Keep changes outside the frozen seed. Report the Python and PCD paths independently, and distinguish a scope or setup limitation from a measured discrepancy.
