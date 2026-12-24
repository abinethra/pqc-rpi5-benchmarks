# 3-Run Reproducibility Summary (Raspberry Pi 5, performance governor @ ~2.40 GHz)

* **Thermal / Throttle State:** Peaked at `57.6'C` at end of Run 3; `throttled=0x0` throughout.
* **Latency Stability (`mean_ns`):** Max cross-run CV across all 54 operations is **2.86%** (`ML-DSA-44` `sign`, `SLH_DSA_PURE_SHA2_128S` `verify`).
* **Delta RSS Stability (`delta_peak_rss_mb`):** Top CVs reach **10.71%–21.42%**, reflecting small absolute spreads (`sd ≈ 0.27–0.59 MB` on `~2.24–2.75 MB` means) amplified by `ru_maxrss` quantization and baseline-process subtraction.

## Top 10 Highest CV% — `mean_ns`

| Algorithm | Op | Mean (ns) | SD (ns) | CV (%) |
| :--- | :--- | ---: | ---: | ---: |
| `ML-DSA-44` | `sign` | 202207.1000 | 5783.8520 | 2.86 |
| `SLH_DSA_PURE_SHA2_128S` | `verify` | 670040.0667 | 19163.9347 | 2.86 |
| `ML-DSA-65` | `sign` | 315470.1967 | 7083.4287 | 2.25 |
| `SLH_DSA_PURE_SHAKE_128S` | `verify` | 1108760.5333 | 19326.0980 | 1.74 |
| `SLH_DSA_PURE_SHAKE_256S` | `verify` | 2333076.2000 | 35645.4147 | 1.53 |
| `ML-DSA-87` | `sign` | 404416.7867 | 5932.0156 | 1.47 |
| `SLH_DSA_PURE_SHAKE_192S` | `verify` | 1601650.4000 | 16070.7932 | 1.00 |
| `SLH_DSA_PURE_SHAKE_192S` | `keygen` | 210235912.6667 | 1978521.1959 | 0.94 |
| `ML-KEM-512` | `keygen` | 22654.0467 | 211.3635 | 0.93 |
| `SLH_DSA_PURE_SHAKE_192F` | `keygen` | 3293727.3733 | 30350.7528 | 0.92 |

## Top 10 Highest CV% — `delta_peak_rss_mb`

| Algorithm | Op | Mean (MB) | SD (MB) | CV (%) |
| :--- | :--- | ---: | ---: | ---: |
| `ML-DSA-87` | `sign` | 2.7393 | 0.5868 | 21.42 |
| `SLH_DSA_PURE_SHA2_256F` | `keygen` | 2.2500 | 0.2979 | 13.24 |
| `SLH_DSA_PURE_SHA2_256S` | `verify` | 2.2447 | 0.2891 | 12.88 |
| `SLH_DSA_PURE_SHA2_192F` | `keygen` | 2.2500 | 0.2842 | 12.63 |
| `SLH_DSA_PURE_SHAKE_128F` | `verify` | 2.4113 | 0.3026 | 12.55 |
| `SLH_DSA_PURE_SHA2_192F` | `verify` | 2.2447 | 0.2749 | 12.25 |
| `ML-DSA-65` | `keygen` | 2.4167 | 0.2794 | 11.56 |
| `SLH_DSA_PURE_SHA2_256F` | `verify` | 2.4113 | 0.2749 | 11.40 |
| `SLH_DSA_PURE_SHAKE_256S` | `verify` | 2.7500 | 0.2979 | 10.83 |
| `SLH_DSA_PURE_SHAKE_256F` | `keygen` | 2.7393 | 0.2934 | 10.71 |
