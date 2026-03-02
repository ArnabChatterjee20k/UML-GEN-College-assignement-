from __future__ import annotations

import json
import os
from typing import Any, Dict, List, Optional

from google import genai


_client: Optional[genai.Client] = None


def _get_client() -> genai.Client:
    global _client
    if _client is not None:
        return _client

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY environment variable is not set")
    print(f"Using Gemini API key: {api_key}")
    _client = genai.Client(api_key=api_key)
    return _client


def call_gemini_json(
    model: str,
    system_prompt: str,
    user_prompt: str,
    temperature: float = 0.2,
) -> Dict[str, Any]:
    """
    Helper that calls a Gemini model and enforces JSON output.
    """
    client = _get_client()

    prompt_parts: List[Any] = []
    if system_prompt:
        prompt_parts.append(system_prompt)
    prompt_parts.append(user_prompt)

    try:
        response = client.models.generate_content(
            model=model,
            contents=prompt_parts,
            config=genai.types.GenerateContentConfig(
                temperature=temperature,
                response_mime_type="application/json",
            ),
        )
    except genai.errors.ClientError as e:  # type: ignore[attr-defined]
        # Provide a clearer error when quota is exhausted or other client-side issues occur.
        raise RuntimeError(f"Gemini API call failed: {e}") from e

    text = response.text
    return json.loads(text)

