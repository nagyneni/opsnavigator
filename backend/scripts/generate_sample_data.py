from __future__ import annotations

import json
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"
LOG_DIR = DATA / "logs"
RUNBOOK_DIR = DATA / "runbooks"
INCIDENT_DIR = DATA / "incidents"

APIS = ["payments-api", "orders-api", "identity-api", "inventory-api", "shipping-api", "customer-api"]
ENVS = ["Dev", "QA", "UAT", "Prod"]
GATEWAYS = ["edge-gw-01", "edge-gw-02", "kong-prod-a", "apigee-u01"]
TEAMS = ["Platform API", "Identity", "Database Operations", "SRE", "Network Edge", "Payments"]

SCENARIOS = [
    {
        "key": "401",
        "status": 401,
        "summary": "Authentication failure",
        "messages": [
            "JWT signature validation failed",
            "Missing Authorization header",
            "API key not found in gateway credential store",
            "Client credential secret rejected by identity provider",
        ],
        "root": "Invalid, missing, or rejected client authentication credentials.",
        "resolution": "Validate Authorization header, API key mapping, client secret rotation, and gateway credential cache.",
        "team": "Identity",
        "severity": "SEV3",
    },
    {
        "key": "403",
        "status": 403,
        "summary": "Authorization failure",
        "messages": [
            "Caller lacks required scope orders.write",
            "Tenant policy denied route access",
            "RBAC rule blocked service account",
            "Entitlement check failed for requested merchant",
        ],
        "root": "Authenticated principal is missing a required scope, role, or tenant entitlement.",
        "resolution": "Compare token scopes and tenant policy against the runbook matrix, then request entitlement correction.",
        "team": "Identity",
        "severity": "SEV3",
    },
    {
        "key": "404",
        "status": 404,
        "summary": "Routing error",
        "messages": [
            "Gateway route not found for /v2/payments/capture",
            "Backend path rewrite produced unmatched route",
            "Deprecated endpoint version requested",
            "Service discovery returned no route target",
        ],
        "root": "Gateway route, version, or path rewrite does not match a deployed backend route.",
        "resolution": "Verify API version, gateway route table, service discovery entry, and recent deployment changes.",
        "team": "Platform API",
        "severity": "SEV4",
    },
    {
        "key": "429",
        "status": 429,
        "summary": "Rate limiting",
        "messages": [
            "Consumer exceeded burst quota",
            "Global gateway throttle engaged",
            "Merchant request rate exceeded tier limit",
            "Retry-After header emitted after spike detection",
        ],
        "root": "Client or tenant exceeded configured rate limit or burst quota.",
        "resolution": "Inspect quota policy, client retry behavior, and Retry-After guidance before changing limits.",
        "team": "Platform API",
        "severity": "SEV3",
    },
    {
        "key": "500",
        "status": 500,
        "summary": "Internal server error",
        "messages": [
            "Unhandled NullReferenceException while mapping response",
            "Application dependency returned unexpected payload",
            "Feature flag branch raised validation exception",
            "Internal handler failed before response serialization",
        ],
        "root": "Application code path raised an unhandled exception.",
        "resolution": "Review stack trace, recent deployments, feature flags, and roll back or patch the failing handler.",
        "team": "SRE",
        "severity": "SEV2",
    },
    {
        "key": "502",
        "status": 502,
        "summary": "Bad gateway",
        "messages": [
            "Upstream reset connection before headers",
            "Gateway received malformed upstream response",
            "Backend pod returned invalid HTTP response",
            "Connection refused by upstream service",
        ],
        "root": "Gateway could not obtain a valid response from the upstream application service.",
        "resolution": "Check upstream pod health, listener ports, deployment readiness, and gateway upstream configuration.",
        "team": "SRE",
        "severity": "SEV2",
    },
    {
        "key": "504",
        "status": 504,
        "summary": "Gateway timeout",
        "messages": [
            "Upstream request exceeded 30000ms timeout",
            "Backend did not respond before gateway deadline",
            "Dependency latency caused gateway timeout",
            "Thread pool saturation delayed response past timeout",
        ],
        "root": "Gateway timed out waiting for a slow or saturated upstream dependency.",
        "resolution": "Check latency metrics, dependency saturation, thread pool utilization, and timeout budget alignment.",
        "team": "SRE",
        "severity": "SEV2",
    },
    {
        "key": "database",
        "status": 500,
        "summary": "Database connection failure",
        "messages": [
            "Database connection pool exhausted",
            "Postgres connection refused from application subnet",
            "SQL timeout acquiring connection",
            "Replica failover left stale database endpoint",
        ],
        "root": "Application cannot acquire a healthy database connection.",
        "resolution": "Validate connection pool saturation, database endpoint, network ACLs, and failover status.",
        "team": "Database Operations",
        "severity": "SEV2",
    },
    {
        "key": "ssl",
        "status": 502,
        "summary": "SSL certificate error",
        "messages": [
            "TLS handshake failed certificate has expired",
            "Upstream certificate common name mismatch",
            "Gateway truststore missing issuing CA",
            "mTLS client certificate rejected by upstream",
        ],
        "root": "Certificate expiry, name mismatch, truststore gap, or mTLS credential issue disrupted TLS.",
        "resolution": "Inspect certificate chain, expiry, SAN, truststore bundle, and mTLS client certificate rotation.",
        "team": "Network Edge",
        "severity": "SEV2",
    },
    {
        "key": "oauth",
        "status": 401,
        "summary": "OAuth token expiration",
        "messages": [
            "OAuth token expired before gateway validation",
            "Refresh token flow failed for client",
            "Token audience mismatch for requested API",
            "JWKS cache stale for rotated signing key",
        ],
        "root": "OAuth token is expired, has wrong audience, or cannot be validated against current signing keys.",
        "resolution": "Refresh token, validate audience and issuer claims, and refresh gateway JWKS cache after key rotation.",
        "team": "Identity",
        "severity": "SEV3",
    },
]


RUNBOOKS = {
    "401-troubleshooting.md": ("401 Authentication Troubleshooting", "401", [
        "Confirm the request includes the Authorization header or configured API key.",
        "Decode the JWT and validate issuer, audience, expiration, and signature.",
        "Check gateway credential cache after client secret or API key rotation.",
        "Use identity provider logs to confirm whether the credential was rejected before reaching the application.",
    ]),
    "403-troubleshooting.md": ("403 Authorization Troubleshooting", "403", [
        "Confirm the caller is authenticated before investigating authorization.",
        "Compare token scopes, roles, and tenant entitlements with the API access matrix.",
        "Check recent RBAC or policy deployments in the gateway.",
        "Escalate entitlement correction to the owning application team when policy and token claims disagree.",
    ]),
    "429-troubleshooting.md": ("429 Rate Limit Troubleshooting", "429", [
        "Identify whether the limit is client, tenant, route, or global gateway based.",
        "Check request volume, burst counters, and Retry-After headers.",
        "Verify client retry behavior uses backoff and does not amplify the incident.",
        "Only raise quota after confirming the traffic is expected and approved by the API owner.",
    ]),
    "500-troubleshooting.md": ("500 Internal Server Error Troubleshooting", "500", [
        "Collect application stack traces and correlate them to recent deployment changes.",
        "Check feature flags, payload validation failures, and dependency response shape changes.",
        "Roll back the deployment or disable the feature flag if the failing handler maps to a new release.",
        "Open a defect with the owning service team when the exception is reproducible.",
    ]),
    "502-troubleshooting.md": ("502 Bad Gateway Troubleshooting", "502", [
        "Check upstream pod health, readiness probes, and restart counts.",
        "Validate gateway upstream target, service port, and protocol configuration.",
        "Inspect upstream logs for malformed responses or connection resets.",
        "Restart or roll back unhealthy upstream deployments only after confirming failed readiness or listener mismatch.",
    ]),
    "504-troubleshooting.md": ("504 Gateway Timeout Troubleshooting", "504", [
        "Measure upstream latency and compare it to the gateway timeout budget.",
        "Check dependency latency, thread pool saturation, and queue depth.",
        "Look for database or downstream API timeouts in the same correlation trace.",
        "Scale or shed load only after identifying the saturated component.",
    ]),
    "database-connectivity.md": ("Database Connectivity Issues", "database", [
        "Check database connection pool usage and waiting request count.",
        "Validate database endpoint, DNS resolution, and recent failover events.",
        "Confirm network ACLs, security groups, and credentials for the application subnet.",
        "Coordinate with Database Operations before changing pool sizes or restarting database nodes.",
    ]),
    "ssl-certificate.md": ("SSL Certificate Issues", "ssl", [
        "Inspect certificate expiry, subject alternative names, and issuing CA chain.",
        "Confirm the gateway truststore contains the correct issuing CA.",
        "Check whether mTLS client certificates were rotated on both gateway and upstream.",
        "Deploy renewed certificates and reload gateway trust only after chain validation passes.",
    ]),
    "oauth-authentication.md": ("OAuth Authentication Issues", "oauth", [
        "Decode the access token and check expiration, issuer, audience, and scopes.",
        "Verify refresh token flow and client credential status in the identity provider.",
        "Refresh gateway JWKS cache after signing key rotation.",
        "Ask clients to request a new token when expiration or audience mismatch is confirmed.",
    ]),
}


def ensure_dirs() -> None:
    for directory in (LOG_DIR, RUNBOOK_DIR, INCIDENT_DIR):
        directory.mkdir(parents=True, exist_ok=True)


def build_logs() -> list[dict]:
    random.seed(42)
    base = datetime(2026, 6, 14, 12, 0, tzinfo=timezone.utc)
    logs: list[dict] = []
    for i in range(240):
        scenario = SCENARIOS[i % len(SCENARIOS)]
        api = random.choice(APIS)
        env = random.choices(ENVS, weights=[1, 1, 1, 4])[0]
        status = scenario["status"]
        duration = random.randint(20, 900)
        if status in (504,):
            duration = random.randint(30000, 45000)
        elif scenario["key"] == "database":
            duration = random.randint(1200, 7000)
        elif status >= 500:
            duration = random.randint(500, 4500)

        correlation_id = f"corr-{100000 + i}"
        entry = {
            "timestamp": (base - timedelta(minutes=i * 3)).isoformat(),
            "level": "ERROR" if status >= 500 or status in (401, 403, 429) else "WARN",
            "service": api,
            "api_name": api,
            "environment": env,
            "gateway": random.choice(GATEWAYS),
            "correlation_id": correlation_id,
            "trace_id": f"trace-{random.randint(10000000, 99999999)}",
            "http_status": status,
            "error_type": scenario["summary"],
            "message": random.choice(scenario["messages"]),
            "client_id": f"client-{random.randint(100, 140)}",
            "route": f"/v{random.choice([1, 2, 3])}/{api.replace('-api', '')}/{random.choice(['create', 'status', 'search', 'capture'])}",
            "duration_ms": duration,
            "upstream": f"{api}.svc.cluster.local",
            "owning_team": scenario["team"],
            "tags": [scenario["key"], str(status), env.lower()],
        }
        logs.append(entry)

    special = [
        ("corr-demo-auth", "identity-api", "Prod", "oauth", "OAuth token expired before gateway validation"),
        ("corr-demo-db", "orders-api", "Prod", "database", "Database connection pool exhausted"),
        ("corr-demo-timeout", "payments-api", "Prod", "504", "Upstream request exceeded 30000ms timeout"),
    ]
    for correlation_id, api, env, key, message in special:
        scenario = next(item for item in SCENARIOS if item["key"] == key)
        logs.append({
            "timestamp": base.isoformat(),
            "level": "ERROR",
            "service": api,
            "api_name": api,
            "environment": env,
            "gateway": "edge-gw-01",
            "correlation_id": correlation_id,
            "trace_id": f"trace-{random.randint(10000000, 99999999)}",
            "http_status": scenario["status"],
            "error_type": scenario["summary"],
            "message": message,
            "client_id": "client-demo",
            "route": f"/v2/{api.replace('-api', '')}/status",
            "duration_ms": 36000 if key == "504" else 4100,
            "upstream": f"{api}.svc.cluster.local",
            "owning_team": scenario["team"],
            "tags": [scenario["key"], str(scenario["status"]), env.lower()],
        })
    return logs


def write_logs(logs: list[dict]) -> None:
    by_env: dict[str, list[dict]] = {}
    for entry in logs:
        by_env.setdefault(entry["environment"].lower(), []).append(entry)
    for env, entries in by_env.items():
        target = LOG_DIR / f"{env}_api_gateway_logs.json"
        target.write_text(json.dumps(entries, indent=2) + "\n", encoding="utf-8")


def write_runbooks() -> None:
    for filename, (title, keyword, steps) in RUNBOOKS.items():
        scenario = next(item for item in SCENARIOS if item["key"] == keyword)
        body = [
            f"# {title}",
            "",
            f"Primary signal: {scenario['summary']}.",
            "",
            f"Likely root cause: {scenario['root']}",
            "",
            "## Evidence To Collect",
            f"- Splunk logs with tags `{keyword}` or HTTP status `{scenario['status']}`.",
            "- Correlation ID, gateway name, upstream target, and environment.",
            "- Recent deployment, policy, credential, or certificate changes.",
            "",
            "## Resolution Steps",
        ]
        body.extend(f"{idx}. {step}" for idx, step in enumerate(steps, start=1))
        body.extend([
            "",
            "## Escalation",
            f"Owning team: {scenario['team']}.",
            f"Typical severity: {scenario['severity']}.",
        ])
        (RUNBOOK_DIR / filename).write_text("\n".join(body) + "\n", encoding="utf-8")


def write_incidents() -> None:
    incidents = []
    for i in range(25):
        scenario = SCENARIOS[i % len(SCENARIOS)]
        api = APIS[i % len(APIS)]
        incidents.append({
            "incident_id": f"INC-{1001 + i}",
            "incident_summary": f"{scenario['summary']} impacting {api} in {random.choice(['Prod', 'UAT', 'QA'])}",
            "root_cause": scenario["root"],
            "resolution": scenario["resolution"],
            "owning_team": scenario["team"],
            "severity": scenario["severity"],
            "related_status": scenario["status"],
            "keywords": [scenario["key"], str(scenario["status"]), api],
        })
    (INCIDENT_DIR / "historical_incidents.json").write_text(json.dumps(incidents, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    ensure_dirs()
    logs = build_logs()
    write_logs(logs)
    write_runbooks()
    write_incidents()
    print(f"Generated {len(logs)} logs, {len(RUNBOOKS)} runbooks, and 25 incidents under {DATA}")


if __name__ == "__main__":
    main()
