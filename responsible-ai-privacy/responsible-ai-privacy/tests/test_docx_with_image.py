"""
mask_doc started image masking with DOCService.processImages, which does not exist (the method
is process_images), so any Word file with a picture failed with AttributeError.
"""
import io
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from docx import Document
import os
import struct
import zlib

from privacy.service.docs_service import DOCService


def _png(width, height):
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    rows = b"".join(b"\x00" + os.urandom(width * 3) for _ in range(height))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b""))


def _docx_with_picture():
    picture = io.BytesIO(_png(48, 48))
    doc = Document()
    doc.add_paragraph("Contact sheet")
    doc.add_paragraph().add_run().add_picture(picture)
    out = io.BytesIO()
    doc.save(out)
    out.seek(0)
    return out


def test_docx_with_a_picture_is_masked_without_crashing():
    calls = []

    def process_images(run, payload, uid):
        calls.append((run, uid))

    payload = {"file": SimpleNamespace(file=_docx_with_picture()), "portfolio": None, "account": None,
               "exclusion": None, "nlp": None, "pii_entities_to_be_redacted": None,
               "score_threshold": 0.4}
    with patch.dict(DOCService.mask_doc.__globals__, {
        "TextPrivacy": MagicMock(**{"text_analyze.return_value": []}),
        "anonymizer": MagicMock(**{
            "_remove_conflicts_and_get_text_manipulation_data.return_value": [],
            "_merge_entities_with_whitespace_between.return_value": []}),
    }), patch.object(DOCService, "process_images", staticmethod(process_images)):
        result = DOCService.mask_doc(payload)

    assert Document(result) is not None
    assert len(calls) == 1
    assert isinstance(calls[0][1], str)
