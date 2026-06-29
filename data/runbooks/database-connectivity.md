# Database Connectivity Issues

Primary signal: Database connection failure.

Likely root cause: Application cannot acquire a healthy database connection.

## Evidence To Collect
- Splunk logs with tags `database` or HTTP status `500`.
- Correlation ID, gateway name, upstream target, and environment.
- Recent deployment, policy, credential, or certificate changes.

## Resolution Steps
1. Check database connection pool usage and waiting request count.
2. Validate database endpoint, DNS resolution, and recent failover events.
3. Confirm network ACLs, security groups, and credentials for the application subnet.
4. Coordinate with Database Operations before changing pool sizes or restarting database nodes.

## Escalation
Owning team: Database Operations.
Typical severity: SEV2.
