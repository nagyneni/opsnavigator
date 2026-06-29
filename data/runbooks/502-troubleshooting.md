# 502 Bad Gateway Troubleshooting

Primary signal: Bad gateway.

Likely root cause: Gateway could not obtain a valid response from the upstream application service.

## Evidence To Collect
- Splunk logs with tags `502` or HTTP status `502`.
- Correlation ID, gateway name, upstream target, and environment.
- Recent deployment, policy, credential, or certificate changes.

## Resolution Steps
1. Check upstream pod health, readiness probes, and restart counts.
2. Validate gateway upstream target, service port, and protocol configuration.
3. Inspect upstream logs for malformed responses or connection resets.
4. Restart or roll back unhealthy upstream deployments only after confirming failed readiness or listener mismatch.

## Escalation
Owning team: SRE.
Typical severity: SEV2.
