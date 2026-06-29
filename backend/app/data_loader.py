from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

from .config import settings


def load_logs() -> list[dict]:
    logs: list[dict] = []
    for path in sorted((settings.data_dir / "logs").glob("*.json")):
        logs.extend(json.loads(path.read_text(encoding="utf-8")))
    return logs


def load_runbooks() -> list[dict]:
    runbooks = []
    for path in sorted((settings.data_dir / "runbooks").glob("*.md")):
        text = path.read_text(encoding="utf-8")
        title = next((line.removeprefix("# ").strip() for line in text.splitlines() if line.startswith("# ")), path.stem)
        runbooks.append({"id": path.stem, "title": title, "path": str(path), "text": text})
    return runbooks


def load_incidents() -> list[dict]:
    path = settings.data_dir / "incidents" / "historical_incidents.json"
    if not path.exists():
        return []
    return json.loads(path.read_text(encoding="utf-8"))


def flatten_document(document: dict) -> str:
    if "text" in document:
        return f"{document.get('title', '')}\n{document['text']}"
    return "\n".join(
        str(document.get(key, ""))
        for key in ("incident_id", "incident_summary", "root_cause", "resolution", "owning_team", "severity", "keywords")
    )


def log_statistics(logs: list[dict], incidents: list[dict]) -> dict:
    by_status = Counter(str(log["http_status"]) for log in logs)
    by_environment = Counter(log["environment"] for log in logs)
    by_error_type = Counter(log["error_type"] for log in logs)
    by_severity = Counter(incident["severity"] for incident in incidents)
    return {
        "total_logs": len(logs),
        "by_status": dict(sorted(by_status.items())),
        "by_environment": dict(sorted(by_environment.items())),
        "by_error_type": dict(by_error_type.most_common(8)),
        "incident_trends": [{"name": key, "value": value} for key, value in sorted(by_severity.items())],
    }


def ensure_data_exists() -> None:
    required = [
        settings.data_dir / "logs",
        settings.data_dir / "runbooks",
        settings.data_dir / "incidents" / "historical_incidents.json",
    ]
    if not all(path.exists() for path in required):
        raise FileNotFoundError(
            "Sample data is missing. Run `python backend/scripts/generate_sample_data.py` from the opsnavigator directory."
        )
