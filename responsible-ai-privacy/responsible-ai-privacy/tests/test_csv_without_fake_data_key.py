"""
The generic /privacy-files/anonymize route builds a payload without a fakeData key. csv_anonymize
read payload.fakeData from a dict-backed AttributeDict, so it raised KeyError after the whole
file had been analyzed, and every CSV sent through that route failed with HTTP 500.
"""
import io
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from privacy.service.csv_service import CSVService


def test_csv_payload_from_the_generic_file_route_is_anonymized():
    payload = {"file": SimpleNamespace(file=io.BytesIO(b"name\nJohn Smith\n")), "nlp": "basic",
               "easyocr": "Tesseract", "portfolio": None, "account": None, "mag_ratio": False,
               "rotation_flag": False, "exclusion": None, "pii_entities_to_be_redacted": None,
               "keys_to_skip": None, "score_threshold": 0.4}
    batch_anonymizer = MagicMock()
    batch_anonymizer.anonymize_dict.return_value = {"name": ["<PERSON>"]}
    with patch.dict(CSVService.csv_anonymize.__globals__, {
        "AnalyzerEngine": MagicMock(),
        "BatchAnalyzerEngine": MagicMock(),
        "BatchAnonymizerEngine": MagicMock(return_value=batch_anonymizer),
    }):
        CSVService.csv_anonymize(payload)
    batch_anonymizer.anonymize_dict.assert_called_once()
