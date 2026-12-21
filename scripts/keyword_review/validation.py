"""Field-level rules shared by the models, CSV import and the JSON validator."""
import re

FORBIDDEN_IDS = {"__proto__", "constructor", "prototype"}
MAX_LABEL_BYTES = 64
CONTROL_CHARS = re.compile(r"[\x00-\x1f\x7f-\x9f]")
EXPORT_RULES = ("leaf", "leaf+ancestors", "hierarchical")
STATUSES = ("active", "deprecated")


def label_problems(label):
    problems = []
    if not isinstance(label, str) or not label.strip():
        return ["label is empty"]
    if CONTROL_CHARS.search(label):
        problems.append("label contains control characters")
    if len(label.encode("utf-8")) > MAX_LABEL_BYTES:
        problems.append(f"label is {len(label.encode('utf-8'))} bytes; IPTC limit is {MAX_LABEL_BYTES}")
    return problems
