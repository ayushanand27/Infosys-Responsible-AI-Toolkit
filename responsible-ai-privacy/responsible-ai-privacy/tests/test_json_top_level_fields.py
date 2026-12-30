"""
JSON anonymize only masked objects inside lists. A plain JSON object such as
{"name": "John Smith", "email": "john@example.com"} and nested objects such as
{"user": {"email": ...}} were returned unchanged, so their PII was never masked.
"""
from unittest.mock import MagicMock

from privacy.service.json_service import JSONService


def _engines():
    batch_analyzer = MagicMock()
    batch_analyzer.analyze_dict.side_effect = lambda item, **kwargs: item
    batch_anonymizer = MagicMock()
    batch_anonymizer.anonymize_dict.side_effect = lambda item: {
        k: "<REDACTED>" if isinstance(v, str) else v for k, v in item.items()}
    return batch_analyzer, batch_anonymizer


def _process(data):
    batch_analyzer, batch_anonymizer = _engines()
    return JSONService.process_dict(data, batch_analyzer, batch_anonymizer, "en", None, None, [],
                                    None, 0.4, None)


def test_top_level_string_fields_are_anonymized():
    result = _process({"name": "John Smith", "email": "john@example.com", "age": 30})
    assert result == {"name": "<REDACTED>", "email": "<REDACTED>", "age": 30}


def test_nested_object_fields_are_anonymized_and_keep_their_shape():
    result = _process({"user": {"name": "John Smith", "contact": {"email": "john@example.com"}}})
    assert result == {"user": {"name": "<REDACTED>", "contact": {"email": "<REDACTED>"}}}


def test_lists_of_objects_still_work_with_other_fields():
    result = _process({"id": 7, "records": [{"name": "Asha"}], "owner": "Ravi"})
    assert result == {"id": 7, "records": [{"name": "<REDACTED>"}], "owner": "<REDACTED>"}
