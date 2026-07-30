"""基于 OpenAI SDK 的大模型访问层。

调用参数与项目根目录 ``llm_test.py`` 中已调通的 Chat Completions demo 保持一致。
SDK 延迟导入，未启用大模型时不会成为纯规则流程的硬依赖。
"""

from __future__ import annotations

import json
import os
import re
from typing import Any, Protocol


class LLMClient(Protocol):
    """模型客户端最小接口；测试时可传入假模型。"""

    def generate_json(self, system_prompt: str, user_payload: dict[str, Any]) -> dict[str, Any]: ...


def _parse_json_object(content: Any) -> dict[str, Any]:
    """解析模型文本，兼容纯 JSON 和 ```json 代码块。"""
    if not isinstance(content, str) or not content.strip():
        raise RuntimeError("大模型返回内容为空")
    text = content.strip()
    fenced = re.fullmatch(r"```(?:json)?\s*(.*?)\s*```", text, flags=re.IGNORECASE | re.DOTALL)
    if fenced:
        text = fenced.group(1).strip()
    try:
        result = json.loads(text)
    except json.JSONDecodeError as exc:
        raise RuntimeError(
            f"大模型未返回合法 JSON（第 {exc.lineno} 行，第 {exc.colno} 列）"
        ) from exc
    if not isinstance(result, dict):
        raise RuntimeError("大模型返回的 JSON 顶层必须是对象")
    return result


class OpenAICompatibleClient:
    """使用 OpenAI SDK 调用 OpenAI 兼容的 Chat Completions 服务。"""

    def __init__(
        self,
        api_key: str,
        model: str,
        base_url: str = "https://api.openai.com/v1",
        timeout: float = 60.0,
        reasoning_effort: str = "high",
        enable_thinking: bool = True,
        client: Any | None = None,
    ):
        if not api_key:
            raise ValueError("LLM_API_KEY 未设置")
        if not model:
            raise ValueError("LLM_MODEL 未设置")
        if not base_url:
            raise ValueError("LLM_BASE_URL 未设置")
        if reasoning_effort not in {"low", "medium", "high"}:
            raise ValueError("LLM_REASONING_EFFORT 必须是 low、medium 或 high")

        self.model = model
        self.base_url = base_url.rstrip("/")
        self.reasoning_effort = reasoning_effort
        self.enable_thinking = enable_thinking
        if client is None:
            try:
                from openai import OpenAI
            except ImportError as exc:
                raise RuntimeError("启用大模型需要安装 OpenAI SDK：pip install openai") from exc
            client = OpenAI(api_key=api_key, base_url=self.base_url, timeout=timeout)
        self._client = client

    @classmethod
    def from_env(cls) -> "OpenAICompatibleClient":
        """读取与 ``llm_test.py`` 相同的三个必需环境变量。"""
        thinking = os.environ.get("LLM_ENABLE_THINKING", "true").strip().lower()
        if thinking not in {"true", "false", "1", "0", "yes", "no"}:
            raise ValueError("LLM_ENABLE_THINKING 必须是 true 或 false")
        return cls(
            api_key=os.environ.get("LLM_API_KEY", ""),
            model=os.environ.get("LLM_MODEL", ""),
            base_url=os.environ.get("LLM_BASE_URL", "https://api.openai.com/v1"),
            timeout=float(os.environ.get("LLM_TIMEOUT", "60")),
            reasoning_effort=os.environ.get("LLM_REASONING_EFFORT", "high").lower(),
            enable_thinking=thinking in {"true", "1", "yes"},
        )

    def generate_json(self, system_prompt: str, user_payload: dict[str, Any]) -> dict[str, Any]:
        """调用模型并返回 JSON 对象；异常交由上层记录后回退到规则结果。"""
        request: dict[str, Any] = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {
                    "role": "user",
                    "content": json.dumps(user_payload, ensure_ascii=False, separators=(",", ":")),
                },
            ],
            "stream": False,
            "reasoning_effort": self.reasoning_effort,
            "extra_body": {
                "thinking": {"type": "enabled" if self.enable_thinking else "disabled"}
            },
        }
        try:
            response = self._client.chat.completions.create(**request)
            content = response.choices[0].message.content
        except Exception as exc:
            # SDK 和各兼容服务的异常类型不同，统一为上层可降级处理的 RuntimeError。
            raise RuntimeError(f"大模型请求失败: {exc}") from exc
        return _parse_json_object(content)
