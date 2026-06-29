# 429 Rate Limit Troubleshooting

Primary signal: Rate limiting.

Likely root cause: Client or tenant exceeded configured rate limit or burst quota.

## Evidence To Collect
- Splunk logs with tags `429` or HTTP status `429`.
- Correlation ID, gateway name, upstream target, and environment.
- Recent deployment, policy, credential, or certificate changes.

## Resolution Steps
1. Identify whether the limit is client, tenant, route, or global gateway based.
2. Check request volume, burst counters, and Retry-After headers.
3. Verify client retry behavior uses backoff and does not amplify the incident.
4. Only raise quota after confirming the traffic is expected and approved by the API owner.

## Escalation
Owning team: Platform API.
Typical severity: SEV3.
