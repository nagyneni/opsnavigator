# 500 Internal Server Error Troubleshooting

Primary signal: Internal server error.

Likely root cause: Application code path raised an unhandled exception.

## Evidence To Collect
- Splunk logs with tags `500` or HTTP status `500`.
- Correlation ID, gateway name, upstream target, and environment.
- Recent deployment, policy, credential, or certificate changes.

## Resolution Steps
1. Collect application stack traces and correlate them to recent deployment changes.
2. Check feature flags, payload validation failures, and dependency response shape changes.
3. Roll back the deployment or disable the feature flag if the failing handler maps to a new release.
4. Open a defect with the owning service team when the exception is reproducible.

## Escalation
Owning team: SRE.
Typical severity: SEV2.
