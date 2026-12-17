from skydive.approvals import request, consume
import pytest

def test_approval_is_one_time():
    action = {"kind": "type", "text": "hello"}
    token = request(action)
    assert consume(token) == action
    with pytest.raises(ValueError):
        consume(token)

def test_unknown_token_rejected():
    with pytest.raises(ValueError):
        consume("not-a-real-token")
