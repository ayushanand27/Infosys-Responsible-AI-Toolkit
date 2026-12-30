"""
Long texts (over 2000 characters, nlp="roberta") are split into chunks. Each chunk must be
an exact slice of the original text, so that entity positions found in a chunk map back to
the right place, and anonymizing chunk by chunk must keep the text between sentences
(newlines, double spaces) as it was.
"""
import re
from unittest.mock import MagicMock, patch

import pytest

from privacy.config.logger import request_id_var
from privacy.service import admin_par, error_dict
from privacy.service.textPrivacy import TextPrivacy, chunk_text

TEXT = (
    "Ravi Kumar lives in Pune.\n\n"
    "Call him on 9876543210 after 6 pm.  He works at Acme.\n"
    "Email: ravi@example.com\n"
)


def fake_sent_tokenize(text):
    """Stand-in for nltk.sent_tokenize: returns sentences as substrings of the text."""
    return [s.strip() for s in re.split(r"(?<=[.!?:])\s+", text) if s.strip()]


def chunks_of(text, tokens_per_sentence):
    tokenizer = MagicMock()
    tokenizer.encode.side_effect = lambda s, **kw: list(range(tokens_per_sentence * len(fake_sent_tokenize(s))))
    # Patch the globals the function really uses (other tests may reload the module)
    with patch.dict(chunk_text.__globals__, {"sent_tokenize": fake_sent_tokenize, "tokenizer": tokenizer}):
        return chunk_text(text, chunk_size=500)


@pytest.mark.parametrize("tokens_per_sentence", [10, 300, 600])
def test_chunks_are_slices_of_the_original_text(tokens_per_sentence):
    chunks = chunks_of(TEXT, tokens_per_sentence)
    assert chunks
    for chunk, start in chunks:
        assert TEXT[start:start + len(chunk)] == chunk


def test_chunked_anonymize_keeps_newlines_and_spacing(mock_request_id):
    analyzer = MagicMock()
    analyzer.analyze.return_value = []
    tokenizer = MagicMock()
    tokenizer.encode.side_effect = lambda s, **kw: list(range(300 * len(fake_sent_tokenize(s))))
    module_globals = TextPrivacy.chunk_analyze_and_anonymize_unified.__globals__
    with patch.dict(module_globals, {"select_nlp": MagicMock(return_value=(analyzer, None, None, None, None)),
                                     "sent_tokenize": fake_sent_tokenize, "tokenizer": tokenizer}):
        result = TextPrivacy().chunk_analyze_and_anonymize_unified(
            TEXT, ["PERSON"], [], 0.5, None, {})
    assert result == TEXT


@pytest.fixture
def mock_request_id():
    token = request_id_var.set("chunk-test")
    admin_par["chunk-test"] = {"scoreTreshold": 0.5, "encryption_list": [], "records": []}
    error_dict["chunk-test"] = []
    yield "chunk-test"
    request_id_var.reset(token)
    admin_par.pop("chunk-test", None)
    error_dict.pop("chunk-test", None)
