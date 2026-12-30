"""
The shared registry used by the text, image and other analyzers gets the Hinglish recognizers (issue #71).
conftest replaces presidio_analyzer with mocks, so the test checks the calls made on the registry.
"""
import privacy.service as service_init
from privacy.util.special_recognizers.HinglishRecognizer import HINGLISH_RECOGNIZERS


def test_shared_registry_uses_hinglish_recognizers():
    registry = service_init.registry
    registry.remove_recognizer.assert_any_call("SpacyRecognizer")
    added = [call.args[0] for call in registry.add_recognizer.call_args_list]
    for recognizer in HINGLISH_RECOGNIZERS:
        assert recognizer in added


def test_hinglish_recognizers_added_after_predefined_ones():
    names = [name for name, _, _ in service_init.registry.mock_calls]
    assert names.index("load_predefined_recognizers") < names.index("remove_recognizer")
