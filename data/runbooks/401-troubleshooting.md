# 401 Authentication Troubleshooting

Primary signal: Authentication failure.

Likely root cause: Invalid, missing, or rejected client authentication credentials.

## Evidence To Collect
- Splunk logs with tags `401` or HTTP status `401`.
- Correlation ID, gateway name, upstream target, and environment.
- Recent deployment, policy, credential, or certificate changes.

## Resolution Steps
1. Confirm the request includes the Authorization header or configured API key.
2. Decode the JWT and validate issuer, audience, expiration, and signature.
3. Check gateway credential cache after client secret or API key rotation.
4. Use identity provider logs to confirm whether the credential was rejected before reaching the application.

## Escalation
Owning team: Identity.
Typical severity: SEV3.
