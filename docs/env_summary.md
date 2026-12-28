# Controlled Run Environment Summary (`RBP2`)

Sanitized excerpt of the runtime controls logged in `~/pqc/runs/env_manifest.txt` and `~/pqc/runs/run_3x.log` on `RBP2`:

- **Hardware:** Raspberry Pi 5 Model B Rev 1.1 (`aarch64`)
- **OS / Kernel:** Debian 13.6 (`trixie`), kernel `6.18.39+rpt-rpi-2712`
- **Python Environment:** Python `3.13.5` (`~/pqc/venv`)
- **Cryptographic Stack:** `liboqs` `0.16.0`, `liboqs-python` `0.16.0.2` (41 enabled KEMs, 221 enabled signature mechanisms)
- **CPU Governor & Frequency:** `performance` governor across cores (~2.40 GHz; `2400027136` Hz start, `2400023808` Hz at Run 3 end)
- **Thermals & Throttling:** `48.8°C` at start to `57.6°C` at Run 3 end; `throttled=0x0` throughout
- **Run Volume:** 3 controlled runs (`benchmark_time_run{1,2,3}.csv` and `benchmark_resource_run{1,2,3}.csv`, 54 rows per file; 330 total lines across all 6 run CSVs)
- **3-Run vs. Aggregate Verification:**
  - `time`: `rows=54, max_rel_diff=0.032486`
  - `resource`: `rows=54, max_rel_diff=0.144871`
