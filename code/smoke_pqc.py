import oqs

kem_algs = oqs.get_enabled_kem_mechanisms()
sig_algs = oqs.get_enabled_sig_mechanisms()

print(f"Enabled KEMs: {len(kem_algs)} | Sample ML-KEM: {[a for a in kem_algs if 'ML-KEM' in a]}")
print(f"Enabled Sigs: {len(sig_algs)} | Sample ML-DSA: {[a for a in sig_algs if 'ML-DSA' in a]}")

kem_alg = "ML-KEM-768"
with oqs.KeyEncapsulation(kem_alg) as kem:
    public_key = kem.generate_keypair()
    ciphertext, shared_secret_enc = kem.encap_secret(public_key)
    shared_secret_dec = kem.decap_secret(ciphertext)
    assert shared_secret_enc == shared_secret_dec, "ML-KEM shared secret mismatch"
print(f"{kem_alg} OK (shared secret matches)")

dsa_alg = "ML-DSA-65"
message = b"Verify post-quantum signature on Raspberry Pi 5"
with oqs.Signature(dsa_alg) as signer:
    dsa_pk = signer.generate_keypair()
    signature = signer.sign(message)
with oqs.Signature(dsa_alg) as verifier:
    assert verifier.verify(message, signature, dsa_pk), "ML-DSA verification failed"
print(f"{dsa_alg} OK (signature valid)")

slh_alg = "SLH_DSA_PURE_SHA2_128F"
with oqs.Signature(slh_alg) as signer:
    slh_pk = signer.generate_keypair()
    slh_sig = signer.sign(message)
with oqs.Signature(slh_alg) as verifier:
    assert verifier.verify(message, slh_sig, slh_pk), "SLH-DSA verification failed"
print(f"{slh_alg} OK (signature valid)")
