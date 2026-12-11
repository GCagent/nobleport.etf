"""Verify the API dependency without a database or an external identity provider."""
import time
import unittest
from unittest.mock import patch

import jwt
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
from fastapi import Depends, FastAPI, Request
from fastapi.testclient import TestClient

from backend.config.settings import settings
from backend.auth import require_identity


def fixture_credentials(monkeypatch):
    """Create a fresh, ephemeral credential for an isolated integration test."""
    private = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    public = private.public_key().public_bytes(Encoding.PEM, PublicFormat.SubjectPublicKeyInfo)
    monkeypatch.setattr(settings, "jwt_public_key", public.decode())
    monkeypatch.setattr(settings, "jwt_issuer", "https://issuer.invalid")
    monkeypatch.setattr(settings, "jwt_audience", "test-api")
    return {"Authorization": "Bearer " + issue(private)}


def issue(key, **overrides):
    now = int(time.time())
    claims = dict(iss="https://issuer.invalid", aud="test-api", sub="fixture",
                  exp=now + 300, iat=now)
    return jwt.encode({**claims, **overrides}, key, algorithm="RS256")


class BearerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        cls.public = cls.key.public_key().public_bytes(Encoding.PEM, PublicFormat.SubjectPublicKeyInfo)

    def setUp(self):
        config = patch.multiple(
            settings, jwt_public_key=self.public.decode(),
            jwt_issuer="https://issuer.invalid", jwt_audience="test-api"
        )
        config.start()
        self.addCleanup(config.stop)
        app = FastAPI()

        @app.get("/protected", dependencies=[Depends(require_identity)])
        async def protected(request: Request):
            return {"sub": request.state.subject}

        self.client = TestClient(app)

    def call(self, token):
        return self.client.get("/protected", headers={"Authorization": "Bearer " + token})

    def test_valid(self):
        self.assertEqual(self.call(issue(self.key)).json(), {"sub": "fixture"})

    def test_unauthorized(self):
        self.assertEqual(self.client.get("/protected").status_code, 401)
        self.assertEqual(self.call("malformed").status_code, 401)
        for bad in (dict(iss="other"), dict(aud="other"), dict(exp=1), dict(sub=""), dict(exp=None)):
            self.assertEqual(self.call(issue(self.key, **bad)).status_code, 401)
        other = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        self.assertEqual(self.call(issue(other)).status_code, 401)

    def test_missing_config(self):
        for name in ("jwt_issuer", "jwt_audience", "jwt_public_key"):
            with patch.object(settings, name, None):
                self.assertEqual(self.call(issue(self.key)).status_code, 503)
