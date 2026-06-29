# OAuth Authentication Issues

Primary signal: OAuth token expiration.

Likely root cause: OAuth token is expired, has wrong audience, or cannot be validated against current signing keys.

## Evidence To Collect
- Splunk logs with tags `oauth` or HTTP status `401`.
- Correlation ID, gateway name, upstream target, and environment.
- Recent deployment, policy, credential, or certificate changes.

## Resolution Steps
1. Decode the access token and check expiration, issuer, audience, and scopes.
2. Verify refresh token flow and client credential status in the identity provider.
3. Refresh gateway JWKS cache after signing key rotation.
4. Ask clients to request a new token when expiration or audience mismatch is confirmed.

## Escalation
Owning team: Identity.
Typical severity: SEV3.
