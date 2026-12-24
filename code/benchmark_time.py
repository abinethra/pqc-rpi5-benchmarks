import csv
import os
import statistics
import time
import oqs

OUT_CSV = os.path.expanduser("~/pqc/benchmark_time_results.csv")
MESSAGE = b"Raspberry Pi 5 PQC nanosecond benchmark payload"

KEM_WARMUP = 25
KEM_REPEATS = 1000

DSA_WARMUP = 25
DSA_REPEATS = 1000

SLH_F_WARMUP = 2
SLH_F_REPEATS = 25

SLH_S_WARMUP = 1
SLH_S_REPEATS = 5


def summarize(samples_ns):
    return {
        "mean_ns": round(statistics.mean(samples_ns), 2),
        "median_ns": round(statistics.median(samples_ns), 2),
        "stdev_ns": round(statistics.stdev(samples_ns), 2) if len(samples_ns) > 1 else 0.0,
        "min_ns": min(samples_ns),
        "max_ns": max(samples_ns),
    }


def select_algorithms():
    enabled_kems = oqs.get_enabled_kem_mechanisms()
    enabled_sigs = oqs.get_enabled_sig_mechanisms()

    ml_kems = [a for a in enabled_kems if a.startswith("ML-KEM")]
    ml_dsas = [a for a in enabled_sigs if a.startswith("ML-DSA")]
    slh_pure = [
        a for a in enabled_sigs
        if a.startswith(("SLH_DSA_PURE_SHA2_", "SLH_DSA_PURE_SHAKE_"))
    ]
    return ml_kems, ml_dsas, slh_pure


def bench_kem(alg, rows):
    with oqs.KeyEncapsulation(alg) as kem:
        details = kem.details
        pk_len = details["length_public_key"]
        sk_len = details["length_secret_key"]
        ct_len = details["length_ciphertext"]
        ss_len = details["length_shared_secret"]

        for _ in range(KEM_WARMUP):
            pk = kem.generate_keypair()
            ct, ss1 = kem.encap_secret(pk)
            ss2 = kem.decap_secret(ct)
            assert ss1 == ss2

        t_keygen, t_encaps, t_decaps = [], [], []
        pk = None
        ct = None
        ss1 = None

        for _ in range(KEM_REPEATS):
            t0 = time.perf_counter_ns()
            pk = kem.generate_keypair()
            t_keygen.append(time.perf_counter_ns() - t0)

            t0 = time.perf_counter_ns()
            ct, ss1 = kem.encap_secret(pk)
            t_encaps.append(time.perf_counter_ns() - t0)

            t0 = time.perf_counter_ns()
            ss2 = kem.decap_secret(ct)
            t_decaps.append(time.perf_counter_ns() - t0)

            assert ss1 == ss2, f"Shared secret mismatch for {alg}"

        ops = [
            ("keygen", t_keygen, KEM_WARMUP, KEM_REPEATS, len(pk) if pk else pk_len, sk_len, 0),
            ("encaps", t_encaps, KEM_WARMUP, KEM_REPEATS, pk_len, 0, len(ct) if ct else ct_len),
            ("decaps", t_decaps, KEM_WARMUP, KEM_REPEATS, 0, sk_len, len(ct) if ct else ct_len),
        ]

        for op, samples, warmup, repeats, pub_b, sec_b, ct_sig_b in ops:
            stats = summarize(samples)
            rows.append({
                "family": "ML-KEM",
                "algorithm": alg,
                "operation": op,
                "warmup_count": warmup,
                "repeat_count": repeats,
                **stats,
                "public_key_bytes": pub_b,
                "secret_key_bytes": sec_b,
                "ciphertext_or_sig_bytes": ct_sig_b,
                "shared_secret_bytes": ss_len,
            })


def bench_sig(alg, family, warmup, repeats, rows):
    with oqs.Signature(alg) as sig:
        details = sig.details
        pk_len = details["length_public_key"]
        sk_len = details["length_secret_key"]
        sig_len = details["length_signature"]

        for _ in range(warmup):
            pk = sig.generate_keypair()
            s = sig.sign(MESSAGE)
            assert sig.verify(MESSAGE, s, pk)

        t_keygen, t_sign, t_verify = [], [], []
        pk = None
        s = None

        for _ in range(repeats):
            t0 = time.perf_counter_ns()
            pk = sig.generate_keypair()
            t_keygen.append(time.perf_counter_ns() - t0)

            t0 = time.perf_counter_ns()
            s = sig.sign(MESSAGE)
            t_sign.append(time.perf_counter_ns() - t0)

            t0 = time.perf_counter_ns()
            ok = sig.verify(MESSAGE, s, pk)
            t_verify.append(time.perf_counter_ns() - t0)

            assert ok, f"Signature verification failed for {alg}"

        sig_actual_len = len(s) if s else sig_len
        ops = [
            ("keygen", t_keygen, warmup, repeats, len(pk) if pk else pk_len, sk_len, 0),
            ("sign", t_sign, warmup, repeats, pk_len, sk_len, sig_actual_len),
            ("verify", t_verify, warmup, repeats, len(pk) if pk else pk_len, 0, sig_actual_len),
        ]

        for op, samples, w_cnt, r_cnt, pub_b, sec_b, ct_sig_b in ops:
            stats = summarize(samples)
            rows.append({
                "family": family,
                "algorithm": alg,
                "operation": op,
                "warmup_count": w_cnt,
                "repeat_count": r_cnt,
                **stats,
                "public_key_bytes": pub_b,
                "secret_key_bytes": sec_b,
                "ciphertext_or_sig_bytes": ct_sig_b,
                "shared_secret_bytes": 0,
            })


def main():
    ml_kems, ml_dsas, slh_pure = select_algorithms()
    total = len(ml_kems) + len(ml_dsas) + len(slh_pure)
    print(
        f"Selected {total} algorithms: "
        f"{len(ml_kems)} ML-KEM, {len(ml_dsas)} ML-DSA, {len(slh_pure)} SLH-DSA (SHA2/SHAKE pure)",
        flush=True,
    )

    rows = []
    idx = 0

    for alg in ml_kems:
        idx += 1
        print(f"[{idx}/{total}] Benchmarking {alg} (warmup={KEM_WARMUP}, repeats={KEM_REPEATS})...", flush=True)
        bench_kem(alg, rows)

    for alg in ml_dsas:
        idx += 1
        print(f"[{idx}/{total}] Benchmarking {alg} (warmup={DSA_WARMUP}, repeats={DSA_REPEATS})...", flush=True)
        bench_sig(alg, "ML-DSA", DSA_WARMUP, DSA_REPEATS, rows)

    for alg in slh_pure:
        idx += 1
        is_fast = alg.endswith("F")
        warmup = SLH_F_WARMUP if is_fast else SLH_S_WARMUP
        repeats = SLH_F_REPEATS if is_fast else SLH_S_REPEATS
        print(f"[{idx}/{total}] Benchmarking {alg} (warmup={warmup}, repeats={repeats})...", flush=True)
        bench_sig(alg, "SLH-DSA", warmup, repeats, rows)

    fieldnames = [
        "family",
        "algorithm",
        "operation",
        "warmup_count",
        "repeat_count",
        "mean_ns",
        "median_ns",
        "stdev_ns",
        "min_ns",
        "max_ns",
        "public_key_bytes",
        "secret_key_bytes",
        "ciphertext_or_sig_bytes",
        "shared_secret_bytes",
    ]

    with open(OUT_CSV, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print(f"Done. Wrote {len(rows)} summary rows to {OUT_CSV}", flush=True)


if __name__ == "__main__":
    main()
