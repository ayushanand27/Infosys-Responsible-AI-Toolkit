"""
An IP like 8.8.8.8 next to "dns" or "server" must be found however long the text is.
The context slice used start - 100, which wraps around to the end of the text when the
IP is in the first 100 characters of a longer text.
"""
from privacy.util.code_detect.utils.emails_ip_addresses_detection import detect_email_addresses

SENTENCE = "Set the dns to 8.8.8.8 please"


def test_dns_ip_in_short_text():
    assert [m["value"] for m in detect_email_addresses(SENTENCE, {"IP_ADDRESS"})] == ["8.8.8.8"]


def test_dns_ip_at_start_of_long_text():
    text = SENTENCE + "\n" + "# config line\n" * 20
    assert [m["value"] for m in detect_email_addresses(text, {"IP_ADDRESS"})] == ["8.8.8.8"]


def test_version_number_is_still_skipped():
    text = "Upgrade to version 1.2.3.4 today\n" + "# config line\n" * 20
    assert detect_email_addresses(text, {"IP_ADDRESS"}) == []
