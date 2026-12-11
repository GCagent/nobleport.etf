# API authentication and rollout

This branch changes the FastAPI contract. Do not promote it before the
identity provider and callers are ready.

## Request flow

1. An external identity provider authenticates the user and issues an
   RS256 access token for this API. Passwords, refresh tokens and the
   private signing key stay outside this service.
2. Send the access token over HTTPS in the Authorization header using
   the Bearer scheme. Never include it in a URL or public build variable.
3. The private API router in backend/main.py uses backend/auth.py to
   check the signature, issuer, audience, issued-at time, expiry and
   subject. Handlers can read request.state.subject. Invalid credentials
   return 401. Missing or unusable verification configuration returns 503.
4. The health router and framework documentation remain public. The
   Stripe and Buildertrend callbacks use independent signatures.
   Business authorization still needs role and resource checks. A verified
   identity alone grants no approval to spend funds or release work.

## Configuration

Set NOBLEPORT_JWT_ISSUER, NOBLEPORT_JWT_AUDIENCE and
NOBLEPORT_JWT_PUBLIC_KEY in the server environment. Use the exact issuer,
a dedicated API audience and a PEM RSA public key of at least 2048 bits.
Only one public key is configured. Coordinate key rotation with clients
and restart the service. The existing secrets inventory also requires
NOBLEPORT_SECRET_KEY with the local environment provider. Its old
placeholder has been removed. It is independent of JWT verification.

The Next.js dashboard uses fixtures when requests fail. It does not obtain
an access token. Connect an authenticated caller or trusted server proxy
before relying on dashboard data. Never forward a server identity on
behalf of an anonymous caller.

## Callbacks and Stephanie

- FastAPI uses NOBLEPORT_STRIPE_WEBHOOK_SECRET for the raw body and a
  five-minute timestamp window, and NOBLEPORT_BUILDERTREND_WEBHOOK_SECRET
  for the existing X-BT-Signature HMAC contract. Confirm that contract
  with the sender in staging.
- The separate Express service uses STRIPE_WEBHOOK_SECRET with the Stripe
  SDK before JSON parsing. Missing webhook configuration returns 503.
  Keep test and production endpoint secrets separate.
- The Express session ID identifies an in-memory conversation. Start a
  session before sending text. An unknown or closed ID returns 404.
  Restarting the process loses sessions. WebSocket conversation IDs
  and launch gates do not authenticate a human. FastAPI authentication
  does not protect this separate service.

## Verification

Run the backend tests and backend/verification/tests from the repository
root with the backend requirements installed. The bearer tests generate
ephemeral keys. Integration fixtures use signed test tokens. Check the
real provider, client login, access restrictions, token rotation and
duplicate event handling in staging before any release.
