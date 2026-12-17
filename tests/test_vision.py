import pytest
from skydive.vision import _message_text, VisionUnavailable

def test_message_text_string():
    assert _message_text('{"actions": []}') == '{"actions": []}'

def test_message_text_content_blocks():
    assert _message_text([{"type": "text", "text": '{"actions": []}'}]) == '{"actions": []}'

def test_message_text_rejects_unknown_shape():
    with pytest.raises(VisionUnavailable):
        _message_text({"unexpected": True})
