from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
TIME_CSV = BASE_DIR / "benchmark_time_results.csv"
RES_CSV = BASE_DIR / "benchmark_resource_results.csv"

EXPECTED_ALGOS = [
    "ML-KEM-512", "ML-KEM-768", "ML-KEM-1024",
    "ML-DSA-44", "ML-DSA-65", "ML-DSA-87",
    "SLH_DSA_PURE_SHA2_128S", "SLH_DSA_PURE_SHA2_128F",
    "SLH_DSA_PURE_SHA2_192S", "SLH_DSA_PURE_SHA2_192F",
    "SLH_DSA_PURE_SHA2_256S", "SLH_DSA_PURE_SHA2_256F",
    "SLH_DSA_PURE_SHAKE_128S", "SLH_DSA_PURE_SHAKE_128F",
    "SLH_DSA_PURE_SHAKE_192S", "SLH_DSA_PURE_SHAKE_192F",
    "SLH_DSA_PURE_SHAKE_256S", "SLH_DSA_PURE_SHAKE_256F",
]

t_df = pd.read_csv(TIME_CSV)
r_df = pd.read_csv(RES_CSV)

# Normalize algorithm labels for consistent ordering and check coverage
t_df["median_ms"] = t_df["median_ns"] / 1e6
present_t = set(t_df["algorithm"].unique())
present_r = set(r_df["algorithm"].unique())
missing = [a for a in EXPECTED_ALGOS if a not in present_t or a not in present_r]
if missing:
    raise RuntimeError(f"Missing parameter sets in CSVs: {missing}")

# --- 1. Latency chart (all 18 sets, median ms, log scale) ---
ops_order = ["keygen", "encaps", "decaps", "sign", "verify"]
pivot_t = (
    t_df.pivot_table(index="algorithm", columns="operation", values="median_ms", aggfunc="median")
    .reindex(EXPECTED_ALGOS)
)

x = np.arange(len(EXPECTED_ALGOS))
width = 0.16

fig, ax = plt.subplots(figsize=(15, 6.5))
for idx, op in enumerate(ops_order):
    if op not in pivot_t.columns:
        continue
    vals = pivot_t[op].to_numpy(dtype=float)
    offset = (idx - 2) * width
    ax.bar(x + offset, vals, width=width, label=op)

ax.set_yscale("log")
ax.set_ylabel("Median Time (ms, log scale)")
ax.set_title("Raspberry Pi 5 PQC Operation Latency — All 18 Sets (liboqs 0.16.0)")
ax.set_xticks(x)
ax.set_xticklabels(EXPECTED_ALGOS, rotation=35, ha="right", fontsize=9)
ax.grid(axis="y", which="both", linestyle="--", alpha=0.35)
ax.legend(loc="upper left", ncol=5)
fig.tight_layout()
fig.savefig(BASE_DIR / "latency_comparison.png", dpi=200)
plt.close(fig)

# --- 2. Memory chart (all 18 sets, delta_peak_rss_mb by operation) ---
res_ops = ["keygen", "encaps", "decaps", "sign", "verify"]
pivot_r = (
    r_df.pivot_table(index="algorithm", columns="operation", values="delta_peak_rss_mb", aggfunc="max")
    .reindex(EXPECTED_ALGOS)
)

fig, ax = plt.subplots(figsize=(15, 6.5))
for idx, op in enumerate(res_ops):
    if op not in pivot_r.columns:
        continue
    vals = pivot_r[op].to_numpy(dtype=float)
    offset = (idx - 2) * width
    ax.bar(x + offset, vals, width=width, label=op)

ax.set_ylabel("Delta Peak RSS Above Baseline (MB)")
ax.set_title(
    "Raspberry Pi 5 PQC Subprocess Memory Delta (Baseline: 21.844 MB, Max Peak RSS: 24.922 MB)"
)
ax.set_xticks(x)
ax.set_xticklabels(EXPECTED_ALGOS, rotation=35, ha="right", fontsize=9)
ax.grid(axis="y", linestyle="--", alpha=0.35)
ax.legend(loc="upper left", ncol=5)
fig.tight_layout()
fig.savefig(BASE_DIR / "memory_comparison.png", dpi=200)
plt.close(fig)

print("Regenerated latency_comparison.png and memory_comparison.png for all 18 sets.")
