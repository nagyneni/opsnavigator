from __future__ import annotations

import json
import re
from collections import Counter
from hashlib import sha256
from typing import Any

import chromadb
from chromadb.utils import embedding_functions

from .config import settings
from .data_loader import flatten_document, load_incidents, load_logs, load_runbooks
from .schemas import TroubleshootRequest


STATUS_RE = re.compile(r"\b(401|403|404|429|500|502|504)\b")


class LocalHashEmbeddingFunction:
    @staticmethod
    def name() -> str:
        return "default"

    def __call__(self, input: list[str]) -> list[list[float]]:
        return [self._embed(text) for text in input]

    def embed_query(self, input: list[str]) -> list[list[float]]:
        return self(input)

    def embed_documents(self, input: list[str]) -> list[list[float]]:
        return self(input)

    @staticmethod
    def _embed(text: str) -> list[float]:
        vector = [0.0] * 96
        tokens = re.findall(r"[a-z0-9]+", text.lower())
        for token in tokens:
            digest = sha256(token.encode("utf-8")).digest()
            index = int.from_bytes(digest[:2], "big") % len(vector)
            vector[index] += 1.0
        norm = sum(value * value for value in vector) ** 0.5 or 1.0
        return [value / norm for value in vector]


def detect_status(text: str) -> int | None:
    match = STATUS_RE.search(text)
    return int(match.group(1)) if match else None


def keyword_score(query: str, text: str) -> int:
    query_terms = {term for term in re.findall(r"[a-z0-9]+", query.lower()) if len(term) > 2}
    text_lower = text.lower()
    return sum(1 for term in query_terms if term in text_lower)


class OpsRag:
    def __init__(self) -> None:
        self.logs = load_logs()
        self.runbooks = load_runbooks()
        self.incidents = load_incidents()
        self.client = chromadb.PersistentClient(path=str(settings.chroma_dir))
        self.embedding = self._embedding_function()
        self.collection_suffix = "openai" if settings.openai_api_key and settings.use_openai in {"auto", "true", "1"} else "local"
        self.runbook_collection_name = f"runbooks_{self.collection_suffix}"
        self.incident_collection_name = f"incidents_{self.collection_suffix}"
        self.runbook_collection = self.client.get_or_create_collection(
            name=self.runbook_collection_name,
            embedding_function=self.embedding,
            metadata={"hnsw:space": "cosine"},
        )
        self.incident_collection = self.client.get_or_create_collection(
            name=self.incident_collection_name,
            embedding_function=self.embedding,
            metadata={"hnsw:space": "cosine"},
        )
        self._index()

    def _embedding_function(self):
        if settings.openai_api_key and settings.use_openai in {"auto", "true", "1"}:
            return embedding_functions.OpenAIEmbeddingFunction(
                api_key=settings.openai_api_key,
                model_name=settings.openai_embedding_model,
            )
        return LocalHashEmbeddingFunction()

    def _index(self) -> None:
        if self.runbook_collection.count() != len(self.runbooks):
            self.client.delete_collection(self.runbook_collection_name)
            self.runbook_collection = self.client.get_or_create_collection(
                name=self.runbook_collection_name,
                embedding_function=self.embedding,
                metadata={"hnsw:space": "cosine"},
            )
            self.runbook_collection.upsert(
                ids=[item["id"] for item in self.runbooks],
                documents=[flatten_document(item) for item in self.runbooks],
                metadatas=[{"title": item["title"], "path": item["path"]} for item in self.runbooks],
            )

        if self.incident_collection.count() != len(self.incidents):
            self.client.delete_collection(self.incident_collection_name)
            self.incident_collection = self.client.get_or_create_collection(
                name=self.incident_collection_name,
                embedding_function=self.embedding,
                metadata={"hnsw:space": "cosine"},
            )
            self.incident_collection.upsert(
                ids=[item["incident_id"] for item in self.incidents],
                documents=[flatten_document(item) for item in self.incidents],
                metadatas=[
                    {
                        "incident_id": item["incident_id"],
                        "severity": item["severity"],
                        "owning_team": item["owning_team"],
                        "related_status": str(item["related_status"]),
                    }
                    for item in self.incidents
                ],
            )

    def query(self, request: TroubleshootRequest) -> dict[str, Any]:
        query = " ".join(filter(None, [request.error_message, request.api_name, request.correlation_id or "", request.environment]))
        matched_logs = self._search_logs(request)
        runbooks = self._query_collection(self.runbook_collection, query, n_results=3)
        incidents = self._query_collection(self.incident_collection, query, n_results=5)
        return {
            "query": query,
            "logs": matched_logs,
            "runbooks": runbooks,
            "incidents": incidents,
        }

    def _query_collection(self, collection, query: str, n_results: int) -> list[dict]:
        result = collection.query(query_texts=[query], n_results=n_results)
        docs = result.get("documents", [[]])[0]
        ids = result.get("ids", [[]])[0]
        metadatas = result.get("metadatas", [[]])[0]
        distances = result.get("distances", [[]])[0] if result.get("distances") else [None] * len(ids)
        return [
            {"id": doc_id, "document": doc, "metadata": metadata or {}, "distance": distance}
            for doc_id, doc, metadata, distance in zip(ids, docs, metadatas, distances, strict=False)
        ]

    def _search_logs(self, request: TroubleshootRequest) -> list[dict]:
        status = detect_status(request.error_message)
        query = f"{request.error_message} {request.api_name} {request.correlation_id or ''}"
        candidates = []
        for log in self.logs:
            score = 0
            if log["environment"].lower() == request.environment.lower():
                score += 4
            if request.api_name.lower() in log["api_name"].lower():
                score += 5
            if request.correlation_id and request.correlation_id.lower() == log["correlation_id"].lower():
                score += 20
            if status and status == log["http_status"]:
                score += 8
            score += keyword_score(query, json.dumps(log))
            if score > 2:
                candidates.append((score, log))

        candidates.sort(key=lambda item: item[0], reverse=True)
        if candidates:
            return [log for _, log in candidates[:8]]

        fallback = sorted(
            self.logs,
            key=lambda log: keyword_score(query, json.dumps(log)),
            reverse=True,
        )
        return fallback[:5]

    def confidence(self, retrieved: dict[str, Any]) -> str:
        score = 0
        if retrieved["logs"]:
            score += 1
        if len(retrieved["logs"]) >= 3:
            score += 1
        if retrieved["runbooks"]:
            score += 1
        if retrieved["incidents"]:
            score += 1
        top_status = Counter(log["http_status"] for log in retrieved["logs"]).most_common(1)
        if top_status and sum(1 for log in retrieved["logs"] if log["http_status"] == top_status[0][0]) >= 3:
            score += 1
        return "High" if score >= 4 else "Medium" if score >= 2 else "Low"
