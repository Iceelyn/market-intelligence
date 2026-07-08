"""Optional LLM layer: draft structured records from local-language sources.

Uses the Anthropic API to turn a raw Mongolian- or Chinese-language article
into a PolicySignal draft. The draft always requires human review before it
enters the store — the model structures and translates, it does not publish.

This module is optional: the rest of the pipeline runs without the
`anthropic` package or credentials. Install with `pip install -e ".[llm]"`
and set ANTHROPIC_API_KEY (or use an `ant auth login` profile).
"""

from __future__ import annotations

import json

MODEL = "claude-opus-4-8"

POLICY_SCHEMA = {
    "type": "object",
    "properties": {
        "date": {"type": "string", "description": "Publication date, YYYY-MM-DD"},
        "jurisdiction": {
            "type": "string",
            "description": "Issuing jurisdiction, e.g. 'Mongolia', 'China (Inner Mongolia)'",
        },
        "title_original": {"type": "string", "description": "Title in the original language"},
        "language": {"type": "string", "description": "ISO 639-1 code of the source, e.g. 'mn', 'zh'"},
        "summary_en": {
            "type": "string",
            "description": "2-3 sentence English summary of what was announced or decided",
        },
        "expected_impact": {
            "type": "string",
            "description": (
                "One sentence on the likely effect on corridor mineral flows, "
                "prices, or licensing; 'unclear' if the text does not support a judgment"
            ),
        },
    },
    "required": ["date", "jurisdiction", "title_original", "language", "summary_en", "expected_impact"],
    "additionalProperties": False,
}

SYSTEM_PROMPT = (
    "You are an analyst structuring local-language news for a minerals supply "
    "intelligence service covering the Mongolia-China overland corridor. "
    "Extract only what the article states; do not speculate beyond it. "
    "Translate faithfully. If a field cannot be determined from the text, use "
    "'unknown' rather than guessing."
)


def structure_policy_item(article_text: str, source_url: str = "") -> dict:
    """Draft a PolicySignal-shaped dict from raw article text.

    Returns the structured fields; the caller adds provenance (source_id,
    confidence) and submits for human review.
    """
    try:
        import anthropic
    except ImportError as exc:
        raise RuntimeError(
            "The LLM layer needs the anthropic package: pip install -e '.[llm]'"
        ) from exc

    client = anthropic.Anthropic()
    user_content = f"Article text:\n\n{article_text}"
    if source_url:
        user_content += f"\n\nSource URL: {source_url}"

    response = client.messages.create(
        model=MODEL,
        max_tokens=2048,
        thinking={"type": "adaptive"},
        system=SYSTEM_PROMPT,
        output_config={"format": {"type": "json_schema", "schema": POLICY_SCHEMA}},
        messages=[{"role": "user", "content": user_content}],
    )
    if response.stop_reason == "refusal":
        raise RuntimeError("Model declined to process this article; route to human review.")
    text = next(block.text for block in response.content if block.type == "text")
    draft = json.loads(text)
    draft["source_url"] = source_url
    return draft
