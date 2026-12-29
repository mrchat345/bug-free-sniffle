import unittest
from scripts.probe_route import ProbeError, run_probe


def response(content=None, tool_calls=None, finish_reason="stop"):
    message = {"role": "assistant", "content": content}
    if tool_calls is not None:
        message["tool_calls"] = tool_calls
    return {"model": "synthetic", "choices": [{"message": message, "finish_reason": finish_reason}]}


class ProbeTests(unittest.TestCase):
    def test_success_and_tool_history(self):
        call = {"id": "call_1", "type": "function", "function": {"name": "sandbox_echo", "arguments": '{"token":"CHECK_123"}'}}
        replies = iter([response("SANDBOX_OK"), response(tool_calls=[call]), response("ECHO_OK")])
        def send(messages, tools):
            if len(messages) == 3:
                self.assertEqual(messages[-1]["tool_call_id"], "call_1")
                self.assertEqual(messages[-1]["content"], "ECHO_OK")
            return next(replies)
        report = run_probe(send, "example")
        self.assertEqual([r["status"] for r in report["checks"]], ["pass"] * 3)

    def test_invalid_call_is_not_executed(self):
        replies = iter([response("SANDBOX_OK"), response(tool_calls=[{"id": "x", "function": {"name": "delete_file", "arguments": "{}"}}])])
        result = run_probe(lambda *_: next(replies), "example")
        self.assertEqual([r["status"] for r in result["checks"]], ["pass", "fail", "not_run"])

    def test_rate_limit_stops_probe(self):
        calls = 0
        def send(*_):
            nonlocal calls
            calls += 1
            raise ProbeError("rate_limit")
        result = run_probe(send, "example")
        self.assertEqual([r["error"] for r in result["checks"]], ["rate_limit", None, None])
        self.assertEqual(calls, 1)

    def test_truncated_tool_response(self):
        replies = iter([response("SANDBOX_OK"), response(finish_reason="length")])
        result = run_probe(lambda *_: next(replies), "example")
        self.assertEqual([r["error"] for r in result["checks"]], [None, "truncated", None])


if __name__ == "__main__":
    unittest.main()
