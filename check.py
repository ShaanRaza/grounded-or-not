"""Offline extractive policy checker."""
import argparse
import json
import re
import unicodedata


def key(text):
    normalized = unicodedata.normalize("NFC", text)
    return " ".join(normalized.removesuffix(".").split())


# Each lookbehind groups abbreviations of the same length.
BOUNDARY = re.compile(
    r"(?<=[.!?])(?<!\b(?:Mr|Ms|Dr)\.)(?<!\b(?:e\.g|i\.e|Mrs)\.)(?<!\bProf\.)\s+",
    re.IGNORECASE,
)
LIST_PREFIX = re.compile(r"^[ \t]*(?:[-*•]|\d+[.)])[ \t]+", re.MULTILINE)


def statements(text, *, reference=False):
    if not isinstance(text, str):
        raise ValueError("Expected a string")
    if reference:
        if not any(c.isalnum() for c in text):
            raise ValueError("Each input needs at least one statement")
        # A heading may qualify every item, including continuation lines.
        blocks = re.split(r"\r?\n[ \t]*\r?\n", text)
        text = "\n\n".join(LIST_PREFIX.split(block, maxsplit=1)[0] for block in blocks)
    else:
        text = LIST_PREFIX.sub("", text)
    result = []
    for part in BOUNDARY.split(text):
        item = part.strip()
        if any(c.isalnum() for c in item):
            result.append(item)
    if not result and not reference:
        raise ValueError("Each input needs at least one statement")
    return result


def reference_index(reference):
    """Keep the first full source passage for each matchable key."""
    evidence = {}
    for passage in statements(reference, reference=True):
        if not passage.rstrip("\"'”’").endswith("?"):
            evidence.setdefault(key(passage), passage)

    return evidence


def check(reference, answer):
    evidence = reference_index(reference)
    results = []
    for claim in statements(answer):
        match = evidence.get(key(claim))
        if match:
            results.append(dict(claim=claim, verdict="supported", evidence=match))
        else:
            results.append(dict(claim=claim, verdict="unsupported",
                                reason="No matching complete reference statement."))
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", help="Policy text")
    parser.add_argument("answer", help="AI answer text")
    args = parser.parse_args()
    try:
        results = check(args.reference, args.answer)
    except ValueError as error:
        parser.error(str(error))
    print(json.dumps(results, ensure_ascii=True, indent=2))


if __name__ == "__main__":
    main()
