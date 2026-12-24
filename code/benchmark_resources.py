import csv
import multiprocessing as mp
import os
import resource
import time
import oqs
import psutil

OUT_CSV = os.path.expanduser("~/pqc/benchmark_resource_results.csv")
MESSAGE = b"Raspberry Pi 5 PQC resource benchmark payload"
MIN_WINDOW_S = 0.25
MAX_ITERS = 50000


def get_peak_rss_kb():
    # On Linux, ru_maxrss is in KiB for RUSAGE_SELF.
    return float(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)


def select_algorithms():
    enabled_kems = oqs.get_enabled_kem_mechanisms()
    enabled_sigs = oqs.get_enabled_sig_mechanisms()

    ml_kems = [("ML-KEM", a) for a in enabled_kems if a.startswith("ML-KEM")]
    ml_dsas = [("ML-DSA", a) for a in enabled_sigs if a.startswith("ML-DSA")]
    slh_pure = [
        ("SLH-DSA", a)
        for a in enabled_sigs
        if a.startswith(("SLH_DSA_PURE_SHA2_", "SLH_DSA_PURE_SHAKE_"))
    ]
    return ml_kems + ml_dsas + slh_pure


def measure_baseline_worker(conn):
    proc = psutil.Process(os.getpid())
    # Touch Python/psutil baseline without instantiating liboqs KEM/Signature contexts.
    t0_wall = time.perf_counter()
    t0_cpu = proc.cpu_times()
    time.sleep(0.05)
    t1_wall = time.perf_counter()
    t1_cpu = proc.cpu_times()

    cpu_delta_s = (t1_cpu.user - t0_cpu.user) + (t1_cpu.system - t0_cpu.system)
    wall_s = max(t1_wall - t0_wall, 1e-9)
    peak_rss_mb = get_peak_rss_kb() / 1024.0
    conn.send({
        "cpu_time_s": cpu_delta_s,
        "wall_time_s": wall_s,
        "peak_rss_mb": peak_rss_mb,
    })
    conn.close()


def worker_bench(family, alg, op, baseline_rss_mb, conn):
    proc = psutil.Process(os.getpid())
    message = MESSAGE

    if family == "ML-KEM":
        kem = oqs.KeyEncapsulation(alg)
        try:
            pk = kem.generate_keypair()
            ct, ss_enc = kem.encap_secret(pk)
            # Warm-up (excluded from timed window)
            for _ in range(3):
                if op == "keygen":
                    pk = kem.generate_keypair()
                elif op == "encaps":
                    ct, ss_enc = kem.encap_secret(pk)
                elif op == "decaps":
                    assert kem.decap_secret(ct) == ss_enc

            start_wall = time.perf_counter()
            start_cpu = proc.cpu_times()
            iters = 0
            while True:
                if op == "keygen":
                    pk = kem.generate_keypair()
                elif op == "encaps":
                    ct, ss_enc = kem.encap_secret(pk)
                elif op == "decaps":
                    assert kem.decap_secret(ct) == ss_enc
                iters += 1
                elapsed = time.perf_counter() - start_wall
                if elapsed >= MIN_WINDOW_S or (op == "keygen" and iters >= MAX_ITERS):
                    break
            end_cpu = proc.cpu_times()
            end_wall = time.perf_counter()
        finally:
            kem.free()
    else:
        sig = oqs.Signature(alg)
        try:
            pk = sig.generate_keypair()
            signature = sig.sign(message)
            # Warm-up (excluded from timed window)
            warmup_n = 1 if alg.endswith("S") else 2
            for _ in range(warmup_n):
                if op == "keygen":
                    pk = sig.generate_keypair()
                elif op == "sign":
                    signature = sig.sign(message)
                elif op == "verify":
                    assert sig.verify(message, signature, pk)

            start_wall = time.perf_counter()
            start_cpu = proc.cpu_times()
            iters = 0
            max_cap = 5 if alg.endswith("S") else (25 if alg.endswith("F") else MAX_ITERS)
            while True:
                if op == "keygen":
                    pk = sig.generate_keypair()
                elif op == "sign":
                    signature = sig.sign(message)
                elif op == "verify":
                    assert sig.verify(message, signature, pk)
                iters += 1
                elapsed = time.perf_counter() - start_wall
                if elapsed >= MIN_WINDOW_S and not (family == "SLH-DSA" and iters < 2):
                    break
                if family == "SLH-DSA" and iters >= max_cap:
                    break
                if iters >= MAX_ITERS:
                    break
            end_cpu = proc.cpu_times()
            end_wall = time.perf_counter()
        finally:
            sig.free()

    user_s = end_cpu.user - start_cpu.user
    sys_s = end_cpu.system - start_cpu.system
    cpu_total_s = user_s + sys_s
    wall_s = max(end_wall - start_wall, 1e-9)
    # Single-core-equivalent utilization (can exceed 100% only if multithreaded)
    cpu_util_pct = (cpu_total_s / wall_s) * 100.0
    peak_rss_mb = get_peak_rss_kb() / 1024.0
    delta_rss_mb = peak_rss_mb - baseline_rss_mb

    conn.send({
        "family": family,
        "algorithm": alg,
        "operation": op,
        "iterations": iters,
        "wall_time_s": round(wall_s, 6),
        "user_cpu_s": round(user_s, 6),
        "sys_cpu_s": round(sys_s, 6),
        "cpu_time_s": round(cpu_total_s, 6),
        "cpu_util_pct": round(cpu_util_pct, 2),
        "baseline_peak_rss_mb": round(baseline_rss_mb, 3),
        "peak_rss_mb": round(peak_rss_mb, 3),
        "delta_peak_rss_mb": round(delta_rss_mb, 3),
    })
    conn.close()


def run_child(target, args):
    ctx = mp.get_context("spawn")
    parent_conn, child_conn = ctx.Pipe(duplex=False)
    p = ctx.Process(target=target, args=(*args, child_conn))
    p.start()
    result = parent_conn.recv()
    p.join()
    if p.exitcode != 0:
        raise RuntimeError(f"Child exited with code {p.exitcode} for {args}")
    return result


def main():
    base = run_child(measure_baseline_worker, ())
    baseline_rss_mb = base["peak_rss_mb"]
    print(f"Baseline child peak RSS: {baseline_rss_mb:.3f} MB", flush=True)

    algs = select_algorithms()
    ops_by_family = {
        "ML-KEM": ["keygen", "encaps", "decaps"],
        "ML-DSA": ["keygen", "sign", "verify"],
        "SLH-DSA": ["keygen", "sign", "verify"],
    }

    rows = []
    total = sum(len(ops_by_family[fam]) for fam, _ in algs)
    idx = 0

    for family, alg in algs:
        for op in ops_by_family[family]:
            idx += 1
            print(f"[{idx}/{total}] {alg} :: {op}", flush=True)
            row = run_child(worker_bench, (family, alg, op, baseline_rss_mb))
            rows.append(row)

    fieldnames = [
        "family",
        "algorithm",
        "operation",
        "iterations",
        "wall_time_s",
        "user_cpu_s",
        "sys_cpu_s",
        "cpu_time_s",
        "cpu_util_pct",
        "baseline_peak_rss_mb",
        "peak_rss_mb",
        "delta_peak_rss_mb",
    ]
    with open(OUT_CSV, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print(f"Wrote {len(rows)} rows to {OUT_CSV}", flush=True)


if __name__ == "__main__":
    main()
