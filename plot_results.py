#!/usr/bin/env python3
from pathlib import Path
import glob
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

REPORT_DIR = Path.home() / "pqc-report"
RUNS_DIR = REPORT_DIR / "runs"

SECURITY_LEVELS = {
    "Level 1 (~128-bit)": [
        "ML-KEM-512",
        "ML-DSA-44",
        "SLH_DSA_PURE_SHA2_128S",
        "SLH_DSA_PURE_SHA2_128F",
        "SLH_DSA_PURE_SHAKE_128S",
        "SLH_DSA_PURE_SHAKE_128F",
    ],
    "Level 3 (~192-bit)": [
        "ML-KEM-768",
        "ML-DSA-65",
        "SLH_DSA_PURE_SHA2_192S",
        "SLH_DSA_PURE_SHA2_192F",
        "SLH_DSA_PURE_SHAKE_192S",
        "SLH_DSA_PURE_SHAKE_192F",
    ],
    "Level 5 (~256-bit)": [
        "ML-KEM-1024",
        "ML-DSA-87",
        "SLH_DSA_PURE_SHA2_256S",
        "SLH_DSA_PURE_SHA2_256F",
        "SLH_DSA_PURE_SHAKE_256S",
        "SLH_DSA_PURE_SHAKE_256F",
    ],
}


def load_csv_bundle(pattern: str, fallback: Path) -> pd.DataFrame:
    files = sorted(glob.glob(pattern))
    if files:
        frames = [pd.read_csv(p).assign(run=i + 1) for i, p in enumerate(files)]
        return pd.concat(frames, ignore_index=True)
    return pd.read_csv(fallback).assign(run=1)


def short_label(alg: str) -> str:
    return (
        alg.replace("SLH_DSA_PURE_", "SLH-")
        .replace("SHA2_", "S2-")
        .replace("SHAKE_", "SK-")
    )


def plot_metric_by_level(
    df: pd.DataFrame,
    value_col: str,
    ylabel: str,
    title: str,
    out_path: Path,
    log_y: bool = False,
    ops_order=("keygen", "encaps/sign", "decaps/verify"),
) -> None:
    fig, axes = plt.subplots(1, 3, figsize=(18, 5.8), layout="constrained")
    for ax, (level_name, algs) in zip(axes, SECURITY_LEVELS.items()):
        sub = df[df["algorithm"].isin(algs)].copy()
        sub["op_group"] = sub["operation"].replace(
            {"encaps": "encaps/sign", "sign": "encaps/sign", "decaps": "decaps/verify", "verify": "decaps/verify"}
        )
        agg = sub.groupby(["algorithm", "op_group"], as_index=False)[value_col].mean()
        piv = agg.pivot(index="algorithm", columns="op_group", values=value_col).reindex(algs)

        x = np.arange(len(algs))
        width = 0.26
        for idx, op in enumerate(ops_order):
            vals = piv[op].to_numpy(dtype=float) if op in piv.columns else np.full(len(algs), np.nan)
            ax.bar(x + (idx - 1) * width, vals, width, label=op)

        if log_y:
            ax.set_yscale("log")
        ax.set_title(level_name)
        ax.set_xticks(x)
        ax.set_xticklabels([short_label(a) for a in algs], rotation=35, ha="right", fontsize=8.5)
        ax.set_ylabel(ylabel)
        ax.grid(axis="y", which="both" if log_y else "major", linestyle="--", alpha=0.35)
        ax.legend(fontsize=8)

    fig.suptitle(title, fontsize=13)
    fig.savefig(out_path, dpi=200)
    plt.close(fig)


def plot_sizes_by_level(time_df: pd.DataFrame, out_path: Path) -> None:
    sizes = (
        time_df.groupby("algorithm", as_index=False)[["public_key_bytes", "ciphertext_or_sig_bytes"]]
        .max()
        .set_index("algorithm")
    )
    fig, axes = plt.subplots(1, 3, figsize=(18, 5.5), layout="constrained")
    for ax, (level_name, algs) in zip(axes, SECURITY_LEVELS.items()):
        sub = sizes.reindex(algs)
        x = np.arange(len(algs))
        ax.bar(x - 0.18, sub["public_key_bytes"], 0.36, label="Public Key (bytes)")
        ax.bar(x + 0.18, sub["ciphertext_or_sig_bytes"], 0.36, label="Ciphertext / Signature (bytes)")
        ax.set_yscale("log")
        ax.set_title(level_name)
        ax.set_xticks(x)
        ax.set_xticklabels([short_label(a) for a in algs], rotation=35, ha="right", fontsize=8.5)
        ax.set_ylabel("Artifact Size (bytes, log scale)")
        ax.grid(axis="y", which="both", linestyle="--", alpha=0.35)
        ax.legend(fontsize=8)

    fig.suptitle("Key & Ciphertext/Signature Sizes by Security Level (liboqs 0.16.0)", fontsize=13)
    fig.savefig(out_path, dpi=200)
    plt.close(fig)


def plot_four_panel_overview(
    time_df: pd.DataFrame,
    res_df: pd.DataFrame,
    out_path: Path,
) -> None:
    algs = [a for group in SECURITY_LEVELS.values() for a in group]
    labels = [short_label(a) for a in algs]
    x = np.arange(len(algs))

    mean_ms = time_df.groupby("algorithm")["mean_ns"].mean().reindex(algs) / 1e6
    peak_rss = res_df.groupby("algorithm")["peak_rss_mb"].mean().reindex(algs)
    cpu_util = res_df.groupby("algorithm")["cpu_util_pct"].mean().reindex(algs)
    sig_bytes = time_df.groupby("algorithm")["ciphertext_or_sig_bytes"].max().reindex(algs)

    fig, axes = plt.subplots(2, 2, figsize=(16, 10), layout="constrained")

    axes[0, 0].bar(x, mean_ms)
    axes[0, 0].set_yscale("log")
    axes[0, 0].set_ylabel("Mean Execution Time (ms, log scale)")
    axes[0, 0].set_title("Execution Time Across All Operations")

    axes[0, 1].bar(x, peak_rss)
    axes[0, 1].set_ylabel("Peak RSS Memory (MB)")
    axes[0, 1].set_title("Process-Isolated Peak Memory (RSS)")

    axes[1, 0].bar(x, cpu_util)
    axes[1, 0].set_ylabel("CPU Utilization (% of 1 core)")
    axes[1, 0].set_title("CPU Utilization (Single-Core Equivalent)")

    axes[1, 1].bar(x, sig_bytes)
    axes[1, 1].set_yscale("log")
    axes[1, 1].set_ylabel("Ciphertext / Signature Size (bytes, log scale)")
    axes[1, 1].set_title("Artifact Size (Ciphertext / Signature)")

    for ax in axes.flat:
        ax.set_xticks(x)
        ax.set_xticklabels(labels, rotation=40, ha="right", fontsize=8)
        ax.grid(axis="y", which="both", linestyle="--", alpha=0.35)

    fig.suptitle("Raspberry Pi 5 PQC Benchmark Overview (18 Algorithms)", fontsize=14)
    fig.savefig(out_path, dpi=200)
    plt.close(fig)


def main() -> None:
    time_df = load_csv_bundle(
        str(RUNS_DIR / "benchmark_time_run*.csv"),
        REPORT_DIR / "benchmark_time_results.csv",
    )
    res_df = load_csv_bundle(
        str(RUNS_DIR / "benchmark_resource_run*.csv"),
        REPORT_DIR / "benchmark_resource_results.csv",
    )
    time_df["mean_ms"] = time_df["mean_ns"] / 1e6

    plot_metric_by_level(
        time_df,
        value_col="mean_ms",
        ylabel="Mean Execution Time (ms, log scale)",
        title="Execution Time by Security Level (Raspberry Pi 5)",
        out_path=REPORT_DIR / "exec_time_by_level.png",
        log_y=True,
    )
    plot_metric_by_level(
        res_df,
        value_col="peak_rss_mb",
        ylabel="Peak RSS Memory (MB)",
        title="Peak Memory (RSS) by Security Level (Raspberry Pi 5)",
        out_path=REPORT_DIR / "peak_memory_by_level.png",
        log_y=False,
    )
    plot_metric_by_level(
        res_df,
        value_col="cpu_util_pct",
        ylabel="CPU Utilization (% of 1 core)",
        title="CPU Utilization by Security Level (Raspberry Pi 5)",
        out_path=REPORT_DIR / "cpu_util_by_level.png",
        log_y=False,
    )
    plot_sizes_by_level(time_df, REPORT_DIR / "artifact_sizes_by_level.png")
    plot_four_panel_overview(time_df, res_df, REPORT_DIR / "pqc_overview_4panel.png")
    print(f"Saved PNG charts to {REPORT_DIR}")


if __name__ == "__main__":
    main()
