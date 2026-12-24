import csv, os, time, psutil, oqs

KEM_ALGS = ["ML-KEM-512", "ML-KEM-768", "ML-KEM-1024"]
SIG_ALGS = [
    "ML-DSA-44", "ML-DSA-65", "ML-DSA-87",
    "SLH_DSA_PURE_SHA2_128S", "SLH_DSA_PURE_SHA2_128F",
    "SLH_DSA_PURE_SHAKE_128S", "SLH_DSA_PURE_SHAKE_128F",
]
KEM_ITERATIONS, SIG_ITERATIONS = 50, 10
MESSAGE = b"Raspberry Pi 5 PQC benchmark payload"
OUT_CSV = os.path.expanduser("~/pqc/results.csv")
proc = psutil.Process(os.getpid())

def rss_mb():
    return proc.memory_info().rss / (1024 * 1024)

rows = []

def rec(family, alg, op, t0, t1):
    rows.append({
        "family": family, "algorithm": alg, "operation": op,
        "elapsed_ms": round((t1 - t0) * 1000, 4),
        "cpu_percent": round(psutil.cpu_percent(interval=None), 2),
        "rss_mb": round(rss_mb(), 3),
    })

for alg in KEM_ALGS:
    if alg not in oqs.get_enabled_kem_mechanisms():
        continue
    with oqs.KeyEncapsulation(alg) as kem:
        for _ in range(KEM_ITERATIONS):
            psutil.cpu_percent(interval=None); t0 = time.perf_counter(); pk = kem.generate_keypair(); rec("ML-KEM", alg, "keygen", t0, time.perf_counter())
            psutil.cpu_percent(interval=None); t0 = time.perf_counter(); ct, ss1 = kem.encap_secret(pk); rec("ML-KEM", alg, "encaps", t0, time.perf_counter())
            psutil.cpu_percent(interval=None); t0 = time.perf_counter(); ss2 = kem.decap_secret(ct); rec("ML-KEM", alg, "decaps", t0, time.perf_counter())
            assert ss1 == ss2
    print("Finished", alg, flush=True)

enabled_sigs = set(oqs.get_enabled_sig_mechanisms())
for alg in SIG_ALGS:
    if alg not in enabled_sigs:
        continue
    fam = "ML-DSA" if alg.startswith("ML-DSA") else "SLH-DSA"
    with oqs.Signature(alg) as sig:
        for _ in range(SIG_ITERATIONS):
            psutil.cpu_percent(interval=None); t0 = time.perf_counter(); pk = sig.generate_keypair(); rec(fam, alg, "keygen", t0, time.perf_counter())
            psutil.cpu_percent(interval=None); t0 = time.perf_counter(); s = sig.sign(MESSAGE); rec(fam, alg, "sign", t0, time.perf_counter())
            psutil.cpu_percent(interval=None); t0 = time.perf_counter(); ok = sig.verify(MESSAGE, s, pk); rec(fam, alg, "verify", t0, time.perf_counter())
            assert ok
    print("Finished", alg, flush=True)

with open(OUT_CSV, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["family","algorithm","operation","elapsed_ms","cpu_percent","rss_mb"])
    w.writeheader()
    w.writerows(rows)
print(f"Saved {len(rows)} rows to {OUT_CSV}")
