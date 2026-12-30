"""
Code redaction must only swap the secret for its tag. It added a space when a secret was at
the very start of a line, or right after another secret.
"""
from privacy.util.code_detect.ner.pii_redaction.utils import get_replacements, redact_pii_text


def _email(text, value):
    start = text.index(value)
    return {"tag": "EMAIL", "value": value, "start": start, "end": start + len(value)}


def test_secret_at_start_of_line_adds_no_space():
    text = "ops@acme.io is the owner"
    new_text, modified = redact_pii_text(text, [_email(text, "ops@acme.io")], get_replacements())
    assert (new_text, modified) == ("<EMAIL> is the owner", True)


def test_secret_in_middle_is_unchanged():
    text = "send to ops@acme.io now"
    new_text, _ = redact_pii_text(text, [_email(text, "ops@acme.io")], get_replacements())
    assert new_text == "send to <EMAIL> now"


def test_references_have_no_extra_space():
    text = "ops@acme.io is the owner"
    _, references, _ = redact_pii_text(text, [_email(text, "ops@acme.io")], get_replacements(), add_references=True)
    assert references == "PI:EMAIL:<EMAIL>END_PI is the owner"
