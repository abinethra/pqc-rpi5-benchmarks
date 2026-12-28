from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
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

# --- 1. CPU usage chart (from benchmark_resource_results.csv) ---
r_df = pd.read_csv(RES_CSV)
r_df["algorithm"] = r_df["algorithm"].astype(str).str.strip()
r_df["operation"] = r_df["operation"].astype(str).str.strip()

ops_order = ["keygen", "encaps", "decaps", "sign", "verify"]
pivot_c = (
    r_df.pivot_table(index="algorithm", columns="operation", values="cpu_util_pct", aggfunc="max")
    .reindex(EXPECTED_ALGOS)
)

x = np.arange(len(EXPECTED_ALGOS))
width = 0.16

fig, ax = plt.subplots(figsize=(15.5, 7.2))
for idx, op in enumerate(ops_order):
    if op not in pivot_c.columns:
        continue
    vals = pivot_c[op].to_numpy(dtype=float)
    ax.bar(x + (idx - 2) * width, vals, width=width, label=op)

ax.axhline(100, color="gray", linestyle=":", linewidth=1.2, label="100% (1 core)")
ax.set_ylabel("CPU Utilization (%)")
ax.set_title("Raspberry Pi 5 PQC CPU Utilization — All 18 Sets (liboqs 0.16.0)", pad=36)
ax.set_xticks(x)
ax.set_xticklabels(EXPECTED_ALGOS, rotation=35, ha="right", fontsize=9)
ax.grid(axis="y", linestyle="--", alpha=0.35)
ax.legend(loc="center", bbox_to_anchor=(0.5, 1.06), ncol=6, frameon=True)
fig.tight_layout()
fig.savefig(BASE_DIR / "cpu_comparison.png", dpi=200, bbox_inches="tight")
plt.close(fig)

# --- 2. Artifact sizes chart (FIPS 203 / 204 / 205 reference bytes) ---
size_rows = [
    ("ML-KEM-512", 800, 1632, 768),
    ("ML-KEM-768", 1184, 2400, 1088),
    ("ML-KEM-1024", 1568, 3168, 1568),
    ("ML-DSA-44", 1312, 2560, 2420),
    ("ML-DSA-65", 1952, 4032, 3309),
    ("ML-DSA-87", 2592, 4896, 4627),
    ("SLH-DSA-128s", 32, 64, 7856),
    ("SLH-DSA-128f", 32, 64, 17088),
    ("SLH-DSA-192s", 48, 96, 16224),
    ("SLH-DSA-192f", 48, 96, 35664),
    ("SLH-DSA-256s", 64, 128, 29792),
    ("SLH-DSA-256f", 64, 128, 49856),
]
labels = [r[0] for r in size_rows]
pk = np.array([r[1] for r in size_rows], dtype=float)
sk = np.array([r[2] for r in size_rows], dtype=float)
ct_sig = np.array([r[3] for r in size_rows], dtype=float)

sx = np.arange(len(labels))
sw = 0.26

fig, ax = plt.subplots(figsize=(14.5, 6.5))
ax.bar(sx - sw, pk, width=sw, label="Public key")
ax.bar(sx, sk, width=sw, label="Secret key")
ax.bar(sx + sw, ct_sig, width=sw, label="Ciphertext / signature")

ax.set_yscale("log")
ax.set_ylabel("Size (bytes, log scale)")
ax.set_title("NIST PQC Reference Key & Output Sizes (FIPS 203/204/205)", pad=36)
ax.set_xticks(sx)
ax.set_xticklabels(labels, rotation=30, ha="right", fontsize=9)
ax.grid(axis="y", which="both", linestyle="--", alpha=0.35)
ax.legend(loc="center", bbox_to_anchor=(0.5, 1.06), ncol=3, frameon=True)
fig.tight_layout()
fig.savefig(BASE_DIR / "sizes_comparison.png", dpi=200, bbox_inches="tight")
plt.close(fig)

print("Generated cpu_comparison.png and sizes_comparison.png")
