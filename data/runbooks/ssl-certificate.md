# SSL Certificate Issues

Primary signal: SSL certificate error.

Likely root cause: Certificate expiry, name mismatch, truststore gap, or mTLS credential issue disrupted TLS.

## Evidence To Collect
- Splunk logs with tags `ssl` or HTTP status `502`.
- Correlation ID, gateway name, upstream target, and environment.
- Recent deployment, policy, credential, or certificate changes.

## Resolution Steps
1. Inspect certificate expiry, subject alternative names, and issuing CA chain.
2. Confirm the gateway truststore contains the correct issuing CA.
3. Check whether mTLS client certificates were rotated on both gateway and upstream.
4. Deploy renewed certificates and reload gateway trust only after chain validation passes.

## Escalation
Owning team: Network Edge.
Typical severity: SEV2.
