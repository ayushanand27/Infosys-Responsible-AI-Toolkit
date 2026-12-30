"""
CSV anonymize for a portfolio/account whose custom entity is a regex Pattern used Pattern and
PatternRecognizer without importing them, so every such request failed with NameError.
"""
import io
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from privacy.service.csv_service import CSVService


def test_portfolio_with_custom_pattern_entity_is_anonymized():
    record = {"RecogType": "Pattern", "isPreDefined": "No", "Context": "emp,id", "Score": 0.8}
    api = MagicMock()
    api.request.return_value = (["EMP_ID"], [["EMP[0-9]{4}"]], [])
    api.getRecord.return_value = record
    batch_analyzer = MagicMock()
    batch_analyzer.analyze_dict.return_value = []
    batch_anonymizer = MagicMock()
    batch_anonymizer.anonymize_dict.return_value = {"id": ["<EMP_ID>"]}
    registry = MagicMock()
    request_id = MagicMock()
    request_id.get.return_value = "rid"
    payload = {"file": SimpleNamespace(file=io.BytesIO(b"id\nEMP1234\n")), "keys_to_skip": None,
               "pii_entities_to_be_redacted": None, "portfolio": "p", "account": "a", "nlp": "basic",
               "exclusion": None, "fakeData": False, "score_threshold": 0.4}

    with patch.dict(CSVService.csv_anonymize.__globals__, {
        "ApiCall": api,
        "AnalyzerEngine": MagicMock(),
        "BatchAnalyzerEngine": MagicMock(return_value=batch_analyzer),
        "BatchAnonymizerEngine": MagicMock(return_value=batch_anonymizer),
        "registry": registry,
        "admin_par": {"rid": {"scoreTreshold": 0.5}},
        "request_id_var": request_id,
    }):
        CSVService.csv_anonymize(payload)

    batch_anonymizer.anonymize_dict.assert_called_once()
    registry.add_recognizer.assert_called_once()
