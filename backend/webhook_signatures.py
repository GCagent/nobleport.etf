"""Validate Stripe delivery timestamps and signatures against the raw bytes."""
import hashlib
import hmac
import time


def valid_stripe_signature(payload: bytes, signature: str, secret: str | None) -> bool:
    if not (secret or "").strip() or not signature or not signature.isascii():
        return False
    timestamps, candidates = [], []
    for part in signature.split(","):
        key, _, value = part.strip().partition("=")
        if key == "t":
            timestamps.append(value)
        elif key == "v1":
            candidates.append(value)
    if len(timestamps) != 1:
        return False
    stamp = timestamps[0]
    if not stamp.isdigit() or len(stamp) > 12 or abs(int(time.time()) - int(stamp)) > 300:
        return False
    expected = hmac.new(secret.encode(), stamp.encode() + b"." + payload, hashlib.sha256).hexdigest()
    # A signing-secret rotation can yield several v1 entries.
    return any(hmac.compare_digest(expected, candidate) for candidate in candidates)
