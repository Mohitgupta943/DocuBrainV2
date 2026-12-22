import time
from typing import Literal

from google.genai import errors, types
from pydantic import BaseModel

import prompt_engine
from config import CONFIG
from prompt_engine import build_prompt

RETRYABLE_CODES = {429, 500, 503}
MAX_ATTEMPTS = 3


class RagAnswer(BaseModel):
    status: Literal["answered", "not_found"]
    answer: str
    citations: list[str]


def _call_with_retries(client, prompt):
    """
    Call Gemini, retrying temporary errors (rate limit, overload) with exponential backoff.

    Raises:
        errors.APIError: If the error is not retryable, or all attempts fail.
    """
    config = types.GenerateContentConfig(
        system_instruction=prompt_engine.SYSTEM_PROMPT,
        response_mime_type="application/json",
        response_schema=RagAnswer,
        temperature=0.0,
        max_output_tokens=CONFIG["llm"]["max_output_tokens"],
    )
    for attempt in range(MAX_ATTEMPTS):
        try:
            return client.models.generate_content(
                model=CONFIG["llm"]["model"],
                contents=prompt,
                config=config,
            )
        except errors.APIError as e:
            if e.code not in RETRYABLE_CODES or attempt == MAX_ATTEMPTS - 1:
                raise
            wait = 2 ** attempt  # 1s, then 2s
            print(f"LLM error {e.code}, retrying in {wait}s (attempt {attempt + 1}/{MAX_ATTEMPTS})...")
            time.sleep(wait)


def generate_final_answer_with_llm(query, top_k_results, client):
    """
    Ask the LLM to answer the query using only the top-k chunks.

    Args:
        query (str): The user's question.
        top_k_results (list): (score, chunk) pairs from the retriever.
        client (genai.Client): Gemini API client.

    Returns:
        RagAnswer | None: Parsed answer, or None if the call or parsing failed.
    """
    prompt = build_prompt(query, top_k_results)
    try:
        response = _call_with_retries(client, prompt)
        return RagAnswer.model_validate_json(response.text)
    except Exception as e:
        print(f"Could not answer: {e}")
        return None