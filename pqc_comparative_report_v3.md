# Comparative Report v3: PQC Timing, Artifact Sizes & Process-Isolated Resources (Raspberry Pi 5)

## 1. Executive Summary

Combining warm-up nanosecond timing (`benchmark_time_results.csv`) with subprocess-isolated CPU and RSS measurements (`benchmark_resource_results.csv`, baseline child peak RSS `21.844 MB`) on **Raspberry Pi 5 (`RBP2`, `aarch64`, Debian 13 trixie, `liboqs` 0.16.0, `liboqs-python` 0.16.0.2)**:

* **Memory footprint is nearly flat:** Baseline-subtracted peak RSS stays between **2.062 MB** and **3.078 MB** across all 18 algorithms and 54 operations (`23.906–24.922 MB` total RSS).
* **Compute vs. bandwidth trade-off holds:** `ML-KEM` and `ML-DSA` sustain thousands of ops per `0.25 s` CPU window; `SLH-DSA` `S` signing is CPU-bound (`1.31–3.95 s` for 2 iterations) despite 32–64 B public keys.

## 2. Resource Benchmark Results (54 Isolated Runs)

| Algorithm | Op | Iters | CPU (s) | Util (%) | Peak RSS (MB) | Delta RSS (MB) |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: |
| `ML-KEM-512` | `keygen` | 10979 | 0.2500 | 100.0 | 23.906 | 2.062 |
| `ML-KEM-512` | `encaps` | 9453 | 0.2500 | 100.0 | 23.922 | 2.078 |
| `ML-KEM-512` | `decaps` | 8959 | 0.2500 | 100.0 | 23.922 | 2.078 |
| `ML-KEM-768` | `keygen` | 7311 | 0.2500 | 100.0 | 24.422 | 2.578 |
| `ML-KEM-768` | `encaps` | 6549 | 0.2500 | 100.0 | 24.422 | 2.578 |
| `ML-KEM-768` | `decaps` | 6067 | 0.2500 | 100.0 | 24.422 | 2.578 |
| `ML-KEM-1024` | `keygen` | 5113 | 0.2500 | 100.0 | 23.922 | 2.078 |
| `ML-KEM-1024` | `encaps` | 4656 | 0.2500 | 100.0 | 23.906 | 2.062 |
| `ML-KEM-1024` | `decaps` | 4238 | 0.2500 | 100.0 | 23.922 | 2.078 |
| `ML-DSA-44` | `keygen` | 3374 | 0.2500 | 99.9 | 24.422 | 2.578 |
| `ML-DSA-44` | `sign` | 1238 | 0.2500 | 100.0 | 24.406 | 2.562 |
| `ML-DSA-44` | `verify` | 3477 | 0.2500 | 100.0 | 24.406 | 2.562 |
| `ML-DSA-65` | `keygen` | 1804 | 0.2500 | 100.0 | 24.422 | 2.578 |
| `ML-DSA-65` | `sign` | 830 | 0.2500 | 99.9 | 24.406 | 2.562 |
| `ML-DSA-65` | `verify` | 2142 | 0.2500 | 100.0 | 24.422 | 2.578 |
| `ML-DSA-87` | `keygen` | 1218 | 0.2500 | 100.0 | 24.906 | 3.062 |
| `ML-DSA-87` | `sign` | 606 | 0.2500 | 99.8 | 24.922 | 3.078 |
| `ML-DSA-87` | `verify` | 1271 | 0.2500 | 100.0 | 24.922 | 3.078 |
| `SLH_DSA_PURE_SHA2_128S` | `keygen` | 3 | 0.2600 | 100.8 | 23.922 | 2.078 |
| `SLH_DSA_PURE_SHA2_128S` | `sign` | 2 | 1.3100 | 99.8 | 23.922 | 2.078 |
| `SLH_DSA_PURE_SHA2_128S` | `verify` | 5 | 0.0000 | 0.0 | 23.922 | 2.078 |
| `SLH_DSA_PURE_SHA2_128F` | `keygen` | 25 | 0.0300 | 88.5 | 23.922 | 2.078 |
| `SLH_DSA_PURE_SHA2_128F` | `sign` | 8 | 0.2500 | 99.1 | 23.922 | 2.078 |
| `SLH_DSA_PURE_SHA2_128F` | `verify` | 25 | 0.0500 | 108.2 | 23.922 | 2.078 |
| `SLH_DSA_PURE_SHA2_192S` | `keygen` | 2 | 0.2500 | 99.9 | 23.906 | 2.062 |
| `SLH_DSA_PURE_SHA2_192S` | `sign` | 2 | 2.3300 | 99.8 | 24.406 | 2.562 |
| `SLH_DSA_PURE_SHA2_192S` | `verify` | 5 | 0.0100 | 213.2 | 23.906 | 2.062 |
| `SLH_DSA_PURE_SHA2_192F` | `keygen` | 25 | 0.0500 | 101.8 | 24.422 | 2.578 |
| `SLH_DSA_PURE_SHA2_192F` | `sign` | 5 | 0.2600 | 100.3 | 24.422 | 2.578 |
| `SLH_DSA_PURE_SHA2_192F` | `verify` | 25 | 0.0700 | 101.1 | 23.922 | 2.078 |
| `SLH_DSA_PURE_SHA2_256S` | `keygen` | 4 | 0.3300 | 99.6 | 23.922 | 2.078 |
| `SLH_DSA_PURE_SHA2_256S` | `sign` | 2 | 2.0800 | 100.4 | 24.422 | 2.578 |
| `SLH_DSA_PURE_SHA2_256S` | `verify` | 5 | 0.0000 | 0.0 | 24.422 | 2.578 |
| `SLH_DSA_PURE_SHA2_256F` | `keygen` | 25 | 0.1300 | 100.3 | 24.406 | 2.562 |
| `SLH_DSA_PURE_SHA2_256F` | `sign` | 3 | 0.3200 | 100.1 | 24.422 | 2.578 |
| `SLH_DSA_PURE_SHA2_256F` | `verify` | 25 | 0.0700 | 98.0 | 24.422 | 2.578 |
| `SLH_DSA_PURE_SHAKE_128S` | `keygen` | 2 | 0.2900 | 99.1 | 24.406 | 2.562 |
| `SLH_DSA_PURE_SHAKE_128S` | `sign` | 2 | 2.2300 | 100.0 | 24.406 | 2.562 |
| `SLH_DSA_PURE_SHAKE_128S` | `verify` | 5 | 0.0100 | 173.9 | 24.422 | 2.578 |
| `SLH_DSA_PURE_SHAKE_128F` | `keygen` | 25 | 0.0500 | 88.6 | 24.422 | 2.578 |
| `SLH_DSA_PURE_SHAKE_128F` | `sign` | 5 | 0.2700 | 101.1 | 24.422 | 2.578 |
| `SLH_DSA_PURE_SHAKE_128F` | `verify` | 25 | 0.0800 | 103.5 | 23.922 | 2.078 |
| `SLH_DSA_PURE_SHAKE_192S` | `keygen` | 2 | 0.4300 | 100.7 | 24.406 | 2.562 |
| `SLH_DSA_PURE_SHAKE_192S` | `sign` | 2 | 3.9500 | 100.1 | 24.406 | 2.562 |
| `SLH_DSA_PURE_SHAKE_192S` | `verify` | 5 | 0.0100 | 118.7 | 24.406 | 2.562 |
| `SLH_DSA_PURE_SHAKE_192F` | `keygen` | 25 | 0.0800 | 97.7 | 24.422 | 2.578 |
| `SLH_DSA_PURE_SHAKE_192F` | `sign` | 3 | 0.2600 | 99.3 | 24.922 | 3.078 |
| `SLH_DSA_PURE_SHAKE_192F` | `verify` | 25 | 0.1200 | 101.8 | 24.422 | 2.578 |
| `SLH_DSA_PURE_SHAKE_256S` | `keygen` | 2 | 0.2800 | 101.6 | 24.406 | 2.562 |
| `SLH_DSA_PURE_SHAKE_256S` | `sign` | 2 | 3.6000 | 100.1 | 24.906 | 3.062 |
| `SLH_DSA_PURE_SHAKE_256S` | `verify` | 5 | 0.0200 | 168.7 | 24.922 | 3.078 |
| `SLH_DSA_PURE_SHAKE_256F` | `keygen` | 25 | 0.2100 | 97.4 | 24.922 | 3.078 |
| `SLH_DSA_PURE_SHAKE_256F` | `sign` | 2 | 0.3700 | 100.9 | 24.922 | 3.078 |
| `SLH_DSA_PURE_SHAKE_256F` | `verify` | 25 | 0.1100 | 97.5 | 24.906 | 3.062 |

## 3. Measurement Limitations

* **Monotonic `ru_maxrss` high-water mark:** Linux `RUSAGE_SELF` `ru_maxrss` records process lifetime peak RSS, so subtracting a separate baseline child's peak RSS only approximates C-allocator overhead.
* **Subprocess & warm-up inclusion:** Spawned workers include Python interpreter startup, `liboqs` shared-library loading, and warm-up allocations before the timed loop ends.
* **Short-window CPU quantization:** Very fast capped runs (such as `SLH-DSA` `verify` with 5 iterations) suffer from clock/tick rounding, producing `0.0%` or `>100%` single-core utilization ratios.
* **Single-core utilization scale:** `cpu_util_pct` is not normalized across all 4 cores of the Raspberry Pi 5.
