from typing import Any

import httpx
from fastapi import HTTPException

from src.config import config


OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"


def _extract_chat_text(payload: dict[str, Any]) -> str:
    choices = payload.get("choices", [])
    if not choices:
        return ""
    message = choices[0].get("message", {})
    content = message.get("content")
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        chunks: list[str] = []
        for item in content:
            if isinstance(item, dict) and item.get("type") == "text":
                text = item.get("text")
                if text:
                    chunks.append(text)
        return "".join(chunks)
    return ""


async def create_chat_completion(prompt: str) -> dict[str, Any]:
    if not config.openrouter_api_key:
        raise HTTPException(status_code=500, detail="OpenRouter API key is not configured")

    headers = {
        "Authorization": f"Bearer {config.openrouter_api_key}",
        "Content-Type": "application/json",
    }

    payload = {
        "model": config.openrouter_model,
        "messages": [
            {"role": "user", "content": prompt},
        ],
    }

    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.post(
            f"{OPENROUTER_BASE_URL}/chat/completions",
            headers=headers,
            json=payload,
        )

    if resp.status_code >= 400:
        raise HTTPException(status_code=502, detail=f"OpenRouter API error: {resp.text}")

    data = resp.json()
    return {
        "id": data.get("id"),
        "model": data.get("model"),
        "text": _extract_chat_text(data),
        "raw": data,
    }
