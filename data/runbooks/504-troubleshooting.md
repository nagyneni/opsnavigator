# 504 Gateway Timeout Troubleshooting

Primary signal: Gateway timeout.

Likely root cause: Gateway timed out waiting for a slow or saturated upstream dependency.

## Evidence To Collect
- Splunk logs with tags `504` or HTTP status `504`.
- Correlation ID, gateway name, upstream target, and environment.
- Recent deployment, policy, credential, or certificate changes.

## Resolution Steps
1. Measure upstream latency and compare it to the gateway timeout budget.
2. Check dependency latency, thread pool saturation, and queue depth.
3. Look for database or downstream API timeouts in the same correlation trace.
4. Scale or shed load only after identifying the saturated component.

## Escalation
Owning team: SRE.
Typical severity: SEV2.
