from __future__ import annotations

import json
import logging
import os
from typing import Type, TypeVar

from dotenv import load_dotenv
from openai import APIError, AsyncOpenAI
from pydantic import BaseModel, ValidationError

load_dotenv()

logger = logging.getLogger(__name__)

SchemaT = TypeVar("SchemaT", bound=BaseModel)


class OpenAIConfigError(RuntimeError):
    pass


def get_ai_provider() -> str:
    provider = os.getenv("AI_PROVIDER", "mock").strip().lower()
    if provider not in {"mock", "openai"}:
        raise OpenAIConfigError("AI_PROVIDER must be either 'mock' or 'openai'.")
    return provider


def get_model_name() -> str:
    model = os.getenv("OPENAI_MODEL", "").strip()
    return model or "gpt-4.1-mini"


def get_openai_client() -> AsyncOpenAI:
    if get_ai_provider() != "openai":
        raise OpenAIConfigError("OpenAI client requested while AI_PROVIDER is not set to 'openai'.")
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not api_key:
        raise OpenAIConfigError("OPENAI_API_KEY is not set.")
    return AsyncOpenAI(api_key=api_key)


async def run_json_agent(
    *,
    client: AsyncOpenAI,
    system_prompt: str,
    user_prompt: str,
    schema: Type[SchemaT],
    temperature: float = 0.4,
) -> SchemaT:
    try:
        response = await client.responses.create(
            model=get_model_name(),
            temperature=temperature,
            input=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        )
    except APIError as exc:
        logger.exception("OpenAI API request failed")
        raise RuntimeError("OpenAI request failed. Check your API key and model access.") from exc

    raw_text = (response.output_text or "").strip()
    if not raw_text:
        raise RuntimeError("OpenAI returned an empty response.")

    try:
        payload = json.loads(raw_text)
    except json.JSONDecodeError as exc:
        logger.error("Failed to parse agent response as JSON: %s", raw_text)
        raise RuntimeError("Model returned invalid JSON. Try again.") from exc

    try:
        return schema.model_validate(payload)
    except ValidationError as exc:
        logger.error("Failed to validate agent response: %s", raw_text)
        raise RuntimeError("Model returned an unexpected response shape. Try again.") from exc
