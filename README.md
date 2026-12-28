# PQC Benchmarking on Raspberry Pi 5 (`RBP2`)

Post-Quantum Cryptography (PQC) performance, memory, and correctness benchmarks of NIST-standardized primitives (`ML-KEM-512/768/1024`, `ML-DSA-44/65/87`, and all 12 `SLH_DSA_PURE_*` parameter sets) executed on a Raspberry Pi 5 (`RBP2`).

- **Full Audit Report (Google Doc, V3):** [Post-Quantum Cryptography (PQC) Benchmarking & Audit Report (V3)](https://docs.google.com/document/d/1KupItUoJn_koaclJYD3EftHevPhEGTqdrPi6cDnhAr4/edit?usp=drivesdk&ouid=107200070925437600814)
- **Local Report Copy:** `pqc_comparative_report_v3.md`
- **Audit Status:** Items **#1–#9 Pass** (3-run vs. aggregate diff verified: `time: rows=54, max_rel_diff=0.032486`; `resource: rows=54, max_rel_diff=0.144871`)

## Environment & Stack
- **Hardware:** Raspberry Pi 5 Model B Rev 1.1 (`RBP2`, `aarch64`)
- **OS & Kernel:** Debian 13.6 (`trixie`, kernel `6.18.39+rpt-rpi-2712`)
- **Python Runtime:** Python `3.13.5` (`~/pqc/venv`)
- **Crypto Stack:** `liboqs` `0.16.0` (C library), `liboqs-python` `0.16.0.2` (maintenance release for `liboqs` 0.16.0)
- **Run Controls:** `performance` CPU governor (~2.40 GHz), `48.8°C–57.6°C`, `throttled=0x0` (see [`docs/env_summary.md`](docs/env_summary.md))

## Repository Structure
```text
.
├── README.md
├── requirements.txt
├── .gitignore
├── pqc_comparative_report_v3.md
├── benchmark_time_results.csv
├── benchmark_resource_results.csv
├── latency_comparison.png
├── memory_comparison.png
├── plot_results.py
├── code/
│   ├── benchmark_time.py
│   ├── benchmark_resources.py
│   ├── smoke_pqc.py
│   └── benchmark.py            # Archived legacy entry point
├── docs/
│   └── env_summary.md
└── runs/                       # Raw 3-run CSVs & run manifests (if tracked)
```

## Quick Start
1. Install Dependencies
liboqs 0.16.0 must be available system-wide (or auto-built on first import oqs when PYOQS_VERSION=0.16.0 is set). Then install the Python packages:

Bash
```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```
2. Run the Correctness & Tamper-Rejection Smoke Test
Bash
```
python code/smoke_pqc.py
```
3. Regenerate the Comparison Charts
Bash
```
python plot_results.py
Outputs latency_comparison.png and memory_comparison.png separating ML-KEM from signature families.
```
