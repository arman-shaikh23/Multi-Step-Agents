"""NVIDIA NIM LLM client for chat completions."""

import json
import time
from typing import Any, Dict, List, Optional, Tuple

import httpx

from app.config import get_settings
from app.logging_config import get_logger

logger = get_logger("agent")

# Approximate pricing for cost estimation (USD per 1M tokens)
INPUT_COST_PER_M = 0.05
OUTPUT_COST_PER_M = 0.05


class NIMClient:
    """HTTP client for NVIDIA NIM chat completions API."""

    def __init__(self) -> None:
        self.settings = get_settings()
        self.base_url = self.settings.nvidia_nim_base_url.rstrip("/")
        self.api_key = self.settings.nvidia_nim_api_key
        self.model = self.settings.default_model
        self._total_input_tokens = 0
        self._total_output_tokens = 0

    def reset_token_counts(self) -> None:
        self._total_input_tokens = 0
        self._total_output_tokens = 0

    def get_token_usage(self) -> Dict[str, int]:
        return {
            "input_tokens": self._total_input_tokens,
            "output_tokens": self._total_output_tokens,
            "total_tokens": self._total_input_tokens + self._total_output_tokens,
        }

    def estimate_cost(self) -> float:
        usage = self.get_token_usage()
        cost = (
            usage["input_tokens"] * INPUT_COST_PER_M / 1_000_000
            + usage["output_tokens"] * OUTPUT_COST_PER_M / 1_000_000
        )
        return round(cost, 6)

    async def chat_completion(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.2,
        max_tokens: int = 1024,
        tools: Optional[List[Dict[str, Any]]] = None,
        tool_choice: Optional[str] = None,
    ) -> Tuple[str, Optional[List[Dict[str, Any]]], float]:
        """Send chat completion request. Returns (content, tool_calls, latency_ms)."""
        payload: Dict[str, Any] = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": False,
        }
        if tools:
            payload["tools"] = tools
            payload["tool_choice"] = tool_choice or "auto"

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        start = time.perf_counter()
        async with httpx.AsyncClient(timeout=120.0) as client:
            response = await client.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json=payload,
            )
            response.raise_for_status()
            data = response.json()

        latency_ms = (time.perf_counter() - start) * 1000

        usage = data.get("usage", {})
        self._total_input_tokens += usage.get("prompt_tokens", 0)
        self._total_output_tokens += usage.get("completion_tokens", 0)

        choice = data["choices"][0]["message"]
        content = choice.get("content") or ""
        tool_calls = choice.get("tool_calls")

        logger.info(
            "NIM completion: model=%s latency=%.1fms tokens=%s",
            self.model,
            latency_ms,
            usage,
        )
        return content, tool_calls, latency_ms

    async def simple_completion(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.2,
    ) -> Tuple[str, float]:
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]
        content, _, latency = await self.chat_completion(messages, temperature=temperature)
        return content, latency


_nim_client: Optional[NIMClient] = None


def get_nim_client() -> NIMClient:
    global _nim_client
    if _nim_client is None:
        _nim_client = NIMClient()
    return _nim_client
