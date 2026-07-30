"""轻量级本地知识库。

当前实现没有引入向量模型，适合知识条目不多的原型阶段。以后换成向量数据库时，
只要继续提供 get() 和 search()，智能体的其他代码不需要改动。
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any


def _terms(text: str) -> set[str]:
    """生成适合中英文混合医学文本的轻量检索词。

    英文和数字按完整单词保留；中文生成二元、三元连续片段。例如“免疫组化”会
    产生“免疫”“疫组”“组化”“免疫组”等词，从而实现不依赖分词库的模糊召回。
    """
    normalized = re.sub(r"\s+", "", text.lower())
    words = set(re.findall(r"[a-z0-9_.+-]+", normalized))
    chinese = "".join(re.findall(r"[\u4e00-\u9fff]", normalized))
    words.update(chinese[i : i + 2] for i in range(max(0, len(chinese) - 1)))
    words.update(chinese[i : i + 3] for i in range(max(0, len(chinese) - 2)))
    return {word for word in words if word}


class KnowledgeBase:
    """本地 JSON 知识库；规模增大时可替换为向量数据库。"""

    def __init__(self, documents: list[dict[str, Any]]):
        self.documents = documents
        # 启动时预先建立词项集合，避免每次查询都重复拆分知识文本。
        self._index = {
            doc["id"]: _terms(" ".join([doc.get("title", ""), doc.get("content", ""), *doc.get("tags", [])]))
            for doc in documents
        }

    @classmethod
    def from_json(cls, path: str | Path) -> "KnowledgeBase":
        with Path(path).open("r", encoding="utf-8") as handle:
            payload = json.load(handle)
        return cls(payload["documents"] if isinstance(payload, dict) else payload)

    def get(self, document_id: str) -> dict[str, Any] | None:
        return next((doc for doc in self.documents if doc["id"] == document_id), None)

    def search(self, query: str, limit: int = 5) -> list[dict[str, Any]]:
        """按关键词重叠度查询知识，返回分数最高的若干条。

        标题中的命中权重为 2，正文和标签中的命中权重为 1。retrieval_score 仅用于
        排序和调试，并不是医学风险分数。
        """
        query_terms = _terms(query)
        ranked: list[tuple[float, dict[str, Any]]] = []
        for doc in self.documents:
            doc_terms = self._index[doc["id"]]
            overlap = query_terms & doc_terms
            if not overlap:
                continue
            title_terms = _terms(doc.get("title", ""))
            score = sum(2.0 if term in title_terms else 1.0 for term in overlap)
            # 用查询长度做简单归一化，避免长报告天然获得过高分数。
            score /= max(1.0, len(query_terms) ** 0.5)
            ranked.append((score, doc))
        ranked.sort(key=lambda item: (-item[0], item[1]["id"]))
        return [{**doc, "retrieval_score": round(score, 4)} for score, doc in ranked[:limit]]
