from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


Environment = Literal["Dev", "QA", "UAT", "Prod"]


class TroubleshootRequest(BaseModel):
    error_message: str = Field(..., min_length=2)
    api_name: str = Field(..., min_length=2)
    correlation_id: str | None = None
    environment: Environment = "Prod"


class MatchedLog(BaseModel):
    timestamp: str
    api_name: str
    environment: str
    correlation_id: str
    http_status: int
    error_type: str
    message: str
    gateway: str
    owning_team: str


class TroubleshootResponse(BaseModel):
    root_cause: str
    evidence: list[str]
    resolution_steps: list[str]
    matched_runbook: str
    similar_incidents: list[str]
    confidence: Literal["Low", "Medium", "High"]
    matched_logs: list[MatchedLog]


class StatsResponse(BaseModel):
    total_logs: int
    by_status: dict[str, int]
    by_environment: dict[str, int]
    by_error_type: dict[str, int]
    incident_trends: list[dict[str, int | str]]
