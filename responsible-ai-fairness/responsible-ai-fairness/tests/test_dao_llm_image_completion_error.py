"""
An error from AzureOpenAI image completion must reach the caller, not be replaced by
UnboundLocalError (the `raise e` sat outside the `except` block).
"""
import os
import sys
from unittest.mock import MagicMock

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(__file__)), 'src'))
# service_utils pulls in the whole fairness service; only its name is needed here
sys.modules.setdefault('fairness.service.service_utils', MagicMock())

from fairness.dao.LlmConnection import Azureopenai  # noqa: E402


def test_image_completion_error_is_raised_as_is():
    llm = Azureopenai.__new__(Azureopenai)
    llm.engine = "gpt-4"
    llm.client = MagicMock()
    llm.client.chat.completions.create.side_effect = RuntimeError("rate limit")

    with pytest.raises(RuntimeError, match="rate limit"):
        llm.get_image_completion("Describe the image", "aGVsbG8=")
