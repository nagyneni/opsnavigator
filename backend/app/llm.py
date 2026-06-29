from __future__ import annotations

import json
import re
from collections import Counter
from typing import Any

from openai import OpenAI

from .config import settings


def _extract_resolution_steps(runbook_text: str) -> list[str]:
    steps: list[str] = []
    in_section = False
    for line in runbook_text.splitlines():
        stripped = line.strip()
        if stripped == "## Resolution Steps":
            in_section = True
            continue
        if in_section and stripped.startswith("## "):
            break
        if in_section:
            cleaned = re.sub(r"^\d+\.\s*", "", stripped)
            if cleaned:
                steps.append(cleaned)
    return steps[:4]


def _fallback_response(retrieved: dict[str, Any], confidence: str) -> dict[str, Any]:
    logs = retrieved["logs"]
    runbook = retrieved["runbooks"][0] if retrieved["runbooks"] else {}
    incidents = retrieved["incidents"][:3]
    top_error = Counter(log["error_type"] for log in logs).most_common(1)
    root_cause = "Insufficient matching evidence was retrieved."

    if incidents:
        root_line = next(
            (line for line in incidents[0]["document"].splitlines() if "cannot" in line.lower() or "invalid" in line.lower()),
            "",
        )
        root_cause = root_line or top_error[0][0] if top_error else root_cause
    if logs and not incidents:
        root_cause = f"{top_error[0][0]} observed in matching gateway/application logs."

    evidence = [
        f"{log['timestamp']} {log['environment']} {log['api_name']} returned {log['http_status']}: {log['message']} (correlation {log['correlation_id']})"
        for log in logs[:4]
    ]
    if runbook:
        evidence.append(f"Runbook match: {runbook['metadata'].get('title', runbook['id'])}")

    steps = _extract_resolution_steps(runbook.get("document", "")) if runbook else []
    if not steps:
        steps = ["Review the matched logs and runbook context before changing production configuration."]

    return {
        "root_cause": root_cause,
        "evidence": evidence[:5],
        "resolution_steps": steps,
        "matched_runbook": runbook.get("metadata", {}).get("title", runbook.get("id", "No runbook matched")),
        "similar_incidents": [incident["id"] for incident in incidents],
        "confidence": confidence,
    }


def build_grounded_prompt(retrieved: dict[str, Any], confidence: str) -> str:
    context = {
        "matched_logs": retrieved["logs"][:8],
        "runbooks": retrieved["runbooks"][:3],
        "incidents": retrieved["incidents"][:5],
        "confidence": confidence,
    }
    return f"""
You are OpsNavigator, an operational troubleshooting assistant for support engineers.
Answer only from the retrieved evidence below. Do not invent fixes, owners, commands, or root causes.
If evidence is weak, say so and keep confidence Low or Medium.

Return strict JSON with exactly these keys:
root_cause, evidence, resolution_steps, matched_runbook, similar_incidents, confidence.

Retrieved evidence:
{json.dumps(context, indent=2)}
""".strip()


def generate_response(retrieved: dict[str, Any], confidence: str) -> dict[str, Any]:
    if not settings.openai_api_key or settings.use_openai in {"false", "0", "local"}:
        return _fallback_response(retrieved, confidence)

    client = OpenAI(api_key=settings.openai_api_key)
    prompt = build_grounded_prompt(retrieved, confidence)
    try:
        completion = client.chat.completions.create(
            model=settings.openai_model,
            messages=[
                {"role": "system", "content": "You produce concise, grounded JSON for API incident troubleshooting."},
                {"role": "user", "content": prompt},
            ],
            response_format={"type": "json_object"},
            temperature=0.1,
        )
        content = completion.choices[0].message.content or "{}"
        parsed = json.loads(content)
        return {
            "root_cause": parsed.get("root_cause", ""),
            "evidence": parsed.get("evidence", [])[:6],
            "resolution_steps": parsed.get("resolution_steps", [])[:6],
            "matched_runbook": parsed.get("matched_runbook", ""),
            "similar_incidents": parsed.get("similar_incidents", [])[:5],
            "confidence": parsed.get("confidence", confidence),
        }
    except Exception:
        return _fallback_response(retrieved, confidence)
