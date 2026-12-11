from __future__ import annotations

import re


def apply_dictionary(text: str, dictionary: dict[str, str]) -> str:
    """Replace known spoken phrases with their preferred written form."""
    result = text
    for spoken, written in sorted(dictionary.items(), key=lambda item: -len(item[0])):
        pattern = r"(?<!\w)" + re.escape(spoken) + r"(?!\w)"
        result = re.sub(pattern, written, result, flags=re.IGNORECASE)
    return result


def clean_transcript(text: str, dictionary: dict[str, str] | None = None) -> str:
    result = " ".join((text or "").split())
    result = re.sub(r"\s+([,.!?;:])", r"\1", result)
    result = re.sub(r"([,.!?;:])([A-Za-z])", r"\1 \2", result)
    if dictionary:
        result = apply_dictionary(result, dictionary)
    result = re.sub(
        r"(^|[.!?]\s+)([a-z])",
        lambda match: match.group(1) + match.group(2).upper(),
        result,
    )
    return result.strip()
