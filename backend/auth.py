"""Verify externally issued access tokens for the private business API."""
from functools import lru_cache

import jwt
from cryptography.exceptions import UnsupportedAlgorithm
from cryptography.hazmat.primitives.asymmetric.rsa import RSAPublicKey
from cryptography.hazmat.primitives.serialization import load_pem_public_key
from fastapi import HTTPException, Request, Security
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from backend.config.settings import settings

bearer = HTTPBearer(auto_error=False)


@lru_cache(maxsize=1)
def _verification_key(pem: str) -> RSAPublicKey:
    key = load_pem_public_key(pem.encode())
    if not isinstance(key, RSAPublicKey) or key.key_size < 2048:
        raise ValueError("Invalid RSA verification key")
    return key


def require_identity(
    request: Request,
    credential: HTTPAuthorizationCredentials | None = Security(bearer),
) -> str:
    issuer, audience, pem = settings.jwt_issuer, settings.jwt_audience, settings.jwt_public_key
    if not (issuer and issuer.strip() and audience and audience.strip() and pem):
        raise HTTPException(503, "API identity verification is not configured")
    try:
        key = _verification_key(pem)
    except (TypeError, ValueError, UnsupportedAlgorithm):
        raise HTTPException(503, "API identity verification key is invalid") from None

    denied = HTTPException(401, "Invalid or missing access token", headers={"WWW-Authenticate": "Bearer"})
    if credential is None:
        raise denied
    try:
        claims = jwt.decode(
            credential.credentials, key, algorithms=["RS256"], audience=audience,
            issuer=issuer, options={"require": ["iss", "aud", "sub", "iat", "exp"]},
        )
    except (jwt.InvalidTokenError, TypeError, ValueError, OverflowError):
        raise denied from None
    subject = claims["sub"]
    if not isinstance(subject, str) or not subject.strip():
        raise denied
    request.state.subject = subject
    return subject
