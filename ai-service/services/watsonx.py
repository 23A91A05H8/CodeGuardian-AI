"""
Gemini AI wrapper for CodeGuardian AI.

Uses Google's Gemini API to generate structured JSON responses.
Keeps the existing interface so analyzer.py does not need
to be rewritten during the provider migration.
"""

import ast
import json
import logging
import re
import time
from typing import Any, Optional, Tuple

from google import genai
from google.genai import types

from config import settings

logger = logging.getLogger("codeguardian.gemini")

SYSTEM_PROMPT = """
You are CodeGuardian AI, an expert software engineer and code
security analyst.

Analyze the submitted source code carefully.

Identify:
- Logical errors
- Runtime errors
- Boundary condition errors
- Memory management problems
- Security vulnerabilities
- Code quality issues

Do not invent issues. Only report problems supported by the code.

Return one valid JSON object matching the requested analysis.
Do not include Markdown fences or additional commentary.
"""

# Retry only temporary capacity, rate-limit, and server errors.
# The Google SDK may also retry internally; this is a small outer retry
# to handle temporary failures that remain after the SDK's own retries.
MAX_RETRIES = 3
INITIAL_RETRY_DELAY_SECONDS = 2
RETRYABLE_STATUS_CODES = {429, 500, 502, 503, 504}

_client = None


def is_configured() -> bool:
    """Check whether Gemini credentials are configured."""
    return settings.is_gemini_configured


def _get_client():
    """Create and cache the Gemini client."""
    global _client

    if _client is None:
        if not settings.GEMINI_API_KEY:
            raise ValueError("GEMINI_API_KEY is missing.")

        _client = genai.Client(
            api_key=settings.GEMINI_API_KEY
        )

    return _client


def extract_json(raw_text: str) -> Optional[Any]:
    """Extract valid JSON from Gemini output."""

    if not raw_text or not raw_text.strip():
        return None

    text = raw_text.strip()
    candidates = []

    fence = re.search(
        r"```(?:json)?\s*([\s\S]*?)\s*```",
        text,
        re.IGNORECASE
    )

    if fence:
        candidates.append(fence.group(1).strip())

    candidates.append(text)

    first_obj = text.find("{")
    last_obj = text.rfind("}")

    if first_obj != -1 and last_obj > first_obj:
        candidates.append(text[first_obj:last_obj + 1])

    first_arr = text.find("[")
    last_arr = text.rfind("]")

    if first_arr != -1 and last_arr > first_arr:
        candidates.append(text[first_arr:last_arr + 1])

    for candidate in candidates:
        variants = [
            candidate,
            re.sub(r",\s*([}\]])", r"\1", candidate)
        ]

        for variant in variants:
            try:
                return json.loads(variant, strict=False)
            except (ValueError, TypeError):
                continue

    for candidate in candidates:
        try:
            value = ast.literal_eval(candidate)

            if isinstance(value, (dict, list)):
                return value

        except (ValueError, SyntaxError, TypeError):
            continue

    return None


def _get_status_code(exc: Exception) -> Optional[int]:
    """Extract an HTTP status code from a Gemini SDK exception."""
    status = getattr(exc, "code", None)

    if status is None:
        status = getattr(exc, "status_code", None)

    try:
        return int(status) if status is not None else None
    except (TypeError, ValueError):
        return None


def _is_retryable_error(exc: Exception) -> bool:
    """Return True only for temporary API errors worth retrying."""
    status_code = _get_status_code(exc)

    if status_code in RETRYABLE_STATUS_CODES:
        return True

    # Some SDK/API errors expose the status in their message rather
    # than as a numeric attribute.
    message = str(exc).upper()
    return any(
        marker in message
        for marker in (
            "429 RESOURCE_EXHAUSTED",
            "500 INTERNAL",
            "502 BAD GATEWAY",
            "503 UNAVAILABLE",
            "504 GATEWAY TIMEOUT",
        )
    )


def _call_model(prompt: str) -> str:
    """Send the analysis prompt to Gemini, retrying temporary failures."""

    client = _get_client()

    for attempt in range(MAX_RETRIES + 1):
        try:
            response = client.models.generate_content(
                model=settings.GEMINI_MODEL,
                contents=prompt,
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_PROMPT,
                    temperature=0,
                    max_output_tokens=8192,
                    response_mime_type="application/json",
                ),
            )

            return response.text or ""

        except Exception as exc:
            if attempt >= MAX_RETRIES or not _is_retryable_error(exc):
                raise

            delay = INITIAL_RETRY_DELAY_SECONDS * (2 ** attempt)

            logger.warning(
                "Temporary Gemini API error (attempt %s/%s). "
                "Retrying in %s seconds: %s",
                attempt + 1,
                MAX_RETRIES + 1,
                delay,
                str(exc)[:200],
            )

            time.sleep(delay)

    # The loop either returns a response or raises the last exception.
    raise RuntimeError("Gemini request ended without a response.")


def generate_json(
    prompt: str
) -> Tuple[Optional[Any], Optional[str]]:
    """
    Return (parsed_json, None) on success.

    Return (None, reason) if configuration, API call,
    or JSON parsing fails.
    """

    if not is_configured():
        return None, "Gemini API key is not configured (demo mode)."

    try:
        raw_text = _call_model(prompt)

    except Exception as exc:
        reason = (
            f"Gemini API request failed "
            f"({settings.GEMINI_MODEL}): {str(exc)[:300]}"
        )

        logger.exception("Gemini API request failed")
        return None, reason

    parsed = extract_json(raw_text)

    if parsed is None:
        reason = (
            "Gemini returned an invalid or empty JSON response."
        )

        logger.warning(
            "%s Response preview: %s",
            reason,
            (raw_text or "")[:200]
        )

        return None, reason

    return parsed, None
