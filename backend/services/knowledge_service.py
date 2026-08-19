"""Knowledge base maintenance for the management console.

The runtime knowledge loader reads the JSON file for each module-two process, so
changes made here are picked up by subsequent analyses without a server restart.
"""

from __future__ import annotations

from copy import deepcopy
import json
import os
from pathlib import Path
import re
from typing import Any


PROJECT_ROOT = Path(__file__).resolve().parents[2]


class KnowledgeService:
    def __init__(self, knowledge_path: Path | None = None, rules_path: Path | None = None):
        self.knowledge_path = knowledge_path or PROJECT_ROOT / "risk_agent" / "data" / "knowledge.json"
        self.rules_path = rules_path or PROJECT_ROOT / "risk_agent" / "data" / "rules.json"

    def _load(self) -> dict[str, Any]:
        try:
            payload = json.loads(self.knowledge_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise ValueError(f"知识库文件读取失败: {exc}") from exc
        if not isinstance(payload, dict) or not isinstance(payload.get("documents"), list):
            raise ValueError("知识库文件格式无效，documents 必须为数组")
        return payload

    def _reference_counts(self) -> dict[str, int]:
        try:
            rules = json.loads(self.rules_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise ValueError(f"规则库文件读取失败: {exc}") from exc
        result: dict[str, int] = {}
        for dimension in rules.get("dimensions", []):
            for rule in dimension.get("rules", []):
                for item in rule.get("knowledge_ids", []):
                    document_id = str(item)
                    result[document_id] = result.get(document_id, 0) + 1
        return result

    @staticmethod
    def _normalize_document(document: dict[str, Any], *, expected_id: str | None = None) -> dict[str, Any]:
        required = ("id", "title", "content", "tags", "dimension", "source", "version")
        missing = [key for key in required if key not in document]
        if missing:
            raise ValueError(f"缺少必填字段: {', '.join(missing)}")
        normalized = {key: document[key] for key in required}
        if expected_id is not None:
            normalized["id"] = expected_id
        for key in ("id", "title", "content", "dimension", "source", "version"):
            if not isinstance(normalized[key], str) or not normalized[key].strip():
                raise ValueError(f"字段 {key} 不能为空")
            normalized[key] = normalized[key].strip()
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", normalized["id"]):
            raise ValueError("id 只能包含字母、数字、点、下划线和连字符")
        if not isinstance(normalized["tags"], list) or not normalized["tags"]:
            raise ValueError("tags 至少需要一个标签")
        tags = []
        for tag in normalized["tags"]:
            if not isinstance(tag, str) or not tag.strip():
                raise ValueError("tags 必须是非空字符串数组")
            if tag.strip() not in tags:
                tags.append(tag.strip())
        normalized["tags"] = tags
        return normalized

    def list_documents(self) -> dict[str, Any]:
        payload = self._load()
        reference_counts = self._reference_counts()
        documents = []
        for raw in payload["documents"]:
            document = deepcopy(raw)
            document["referenced"] = document.get("id") in reference_counts
            document["reference_count"] = reference_counts.get(document.get("id"), 0)
            documents.append(document)
        return {
            "documents": documents,
            "dimensions": sorted({str(item.get("dimension")) for item in documents if item.get("dimension")}),
            "referenced_document_count": sum(1 for item in documents if item["referenced"]),
        }

    def _save(self, payload: dict[str, Any]) -> None:
        self.knowledge_path.parent.mkdir(parents=True, exist_ok=True)
        backup_path = self.knowledge_path.with_name(self.knowledge_path.name + ".bak")
        if self.knowledge_path.exists():
            backup_path.write_bytes(self.knowledge_path.read_bytes())
        temp_path = self.knowledge_path.with_name(f".{self.knowledge_path.name}.{os.getpid()}.tmp")
        try:
            temp_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            os.replace(temp_path, self.knowledge_path)
        finally:
            if temp_path.exists():
                temp_path.unlink()

    def create(self, document: dict[str, Any]) -> dict[str, Any]:
        payload = self._load()
        normalized = self._normalize_document(document)
        if any(item.get("id") == normalized["id"] for item in payload["documents"]):
            raise ValueError(f"知识条目 ID 已存在: {normalized['id']}")
        payload["documents"].append(normalized)
        self._save(payload)
        normalized["referenced"] = False
        normalized["reference_count"] = 0
        return normalized

    def update(self, document_id: str, document: dict[str, Any]) -> dict[str, Any]:
        payload = self._load()
        normalized = self._normalize_document({**document, "id": document_id})
        for index, item in enumerate(payload["documents"]):
            if item.get("id") == document_id:
                payload["documents"][index] = normalized
                self._save(payload)
                reference_counts = self._reference_counts()
                normalized["referenced"] = document_id in reference_counts
                normalized["reference_count"] = reference_counts.get(document_id, 0)
                return normalized
        raise KeyError(document_id)

    def delete(self, document_id: str) -> None:
        payload = self._load()
        reference_counts = self._reference_counts()
        if document_id in reference_counts:
            raise ValueError("该知识条目仍被规则引用，不能删除")
        before = len(payload["documents"])
        payload["documents"] = [item for item in payload["documents"] if item.get("id") != document_id]
        if len(payload["documents"]) == before:
            raise KeyError(document_id)
        self._save(payload)


knowledge_service = KnowledgeService()
