# 403 Authorization Troubleshooting

Primary signal: Authorization failure.

Likely root cause: Authenticated principal is missing a required scope, role, or tenant entitlement.

## Evidence To Collect
- Splunk logs with tags `403` or HTTP status `403`.
- Correlation ID, gateway name, upstream target, and environment.
- Recent deployment, policy, credential, or certificate changes.

## Resolution Steps
1. Confirm the caller is authenticated before investigating authorization.
2. Compare token scopes, roles, and tenant entitlements with the API access matrix.
3. Check recent RBAC or policy deployments in the gateway.
4. Escalate entitlement correction to the owning application team when policy and token claims disagree.

## Escalation
Owning team: Identity.
Typical severity: SEV3.
