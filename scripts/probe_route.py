#!/usr/bin/env python3
"""Minimal OpenAI-compatible route probe; never executes model-requested tools."""
import argparse
import getpass
import json
import os
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import Request, HTTPRedirectHandler, build_opener

MAX_BYTES = 1_000_000
TOOL = {
    "type": "function",
    "function": {
        "name": "sandbox_echo",
        "description": "Return the provided test token. This is a synthetic tool.",
        "parameters": {
            "type": "object",
            "properties": {"token": {"type": "string"}},
            "required": ["token"],
            "additionalProperties": False,
        },
    },
}


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class ProbeError(Exception):
    def __init__(self, code):
        self.code = code
        super().__init__(code)


def request_json(base, key, model, messages, timeout=30, tools=None):
    payload = {"model": model, "messages": messages, "stream": False}
    if tools:
        payload["tools"] = tools
    url = urlsplit(base)
    if url.scheme not in ("http", "https") or not url.hostname or url.username or url.password or url.query or url.fragment:
        raise ProbeError("invalid_base_url")
    # Clear HTTP is allowed only via loopback or the explicitly documented Compose service.
    if url.scheme == "http" and url.hostname not in ("127.0.0.1", "localhost", "::1", "omniroute"):
        raise ProbeError("https_required")
    req = Request(base.rstrip("/") + "/chat/completions",
                  data=json.dumps(payload).encode(),
                  headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"},
                  method="POST")
    try:
        with build_opener(NoRedirect()).open(req, timeout=timeout) as response:
            raw = response.read(MAX_BYTES + 1)
        if len(raw) > MAX_BYTES:
            raise ProbeError("response_too_large")
        return json.loads(raw)
    except HTTPError as exc:
        raise ProbeError("rate_limit" if exc.code == 429 else f"http_{exc.code}") from None
    except (URLError, TimeoutError, OSError):
        raise ProbeError("transport_error") from None
    except (ValueError, UnicodeError):
        raise ProbeError("invalid_json") from None


def get_message(data):
    try:
        choice = data["choices"][0]
        if choice.get("finish_reason") == "length":
            raise ProbeError("truncated")
        message = choice["message"]
        if not isinstance(message, dict):
            raise TypeError
        return message
    except (KeyError, IndexError, TypeError, AttributeError):
        raise ProbeError("invalid_response") from None


def run_probe(send, model):
    """Use at most three calls. Report only statuses, timings and model identifiers."""
    results = []
    reported_model = None

    def step(name, action):
        start = time.monotonic()
        try:
            action()
            status, error = "pass", None
        except ProbeError as exc:
            status, error = "fail", exc.code
        results.append({"check": name, "status": status, "error": error,
                        "seconds": round(time.monotonic() - start, 3)})
        return status == "pass"

    def chat():
        nonlocal reported_model
        data = send([{"role": "user", "content": "Reply exactly SANDBOX_OK."}], None)
        if isinstance(data, dict) and isinstance(data.get("model"), str):
            reported_model = data["model"]
        if str(get_message(data).get("content", "")).strip() != "SANDBOX_OK":
            raise ProbeError("unexpected_chat_result")

    chat_passed = step("chat", chat)
    # Do not spend more quota after a rate limit or access/transport failure.
    if not chat_passed and results[-1]["error"] not in ("unexpected_chat_result", "truncated", "invalid_response", "invalid_json"):
        for name in ("tool_call", "tool_result"):
            results.append({"check": name, "status": "not_run", "error": None, "seconds": None})
        return {"requested_model": model, "reported_model": reported_model, "checks": results}
    messages = [{"role": "user", "content": "Call sandbox_echo exactly once with token CHECK_123. After the tool returns, reply with its result exactly."}]

    def tool_call():
        message = get_message(send(messages, [TOOL]))
        try:
            calls = message["tool_calls"]
            if not isinstance(calls, list) or len(calls) != 1:
                raise ValueError
            call = calls[0]
            function = call["function"]
            if not isinstance(call["id"], str) or not call["id"] or function["name"] != "sandbox_echo":
                raise ValueError
            if json.loads(function["arguments"]) != {"token": "CHECK_123"}:
                raise ValueError
        except (KeyError, IndexError, TypeError, ValueError):
            raise ProbeError("invalid_tool_call") from None
        # Add only the validated synthetic call, never execute an external tool.
        messages.append({"role": "assistant", "content": None, "tool_calls": [{"id": call["id"], "type": "function", "function": {"name": "sandbox_echo", "arguments": json.dumps({"token": "CHECK_123"})}}]})
        messages.append({"role": "tool", "tool_call_id": call["id"], "content": "ECHO_OK"})

    if step("tool_call", tool_call):
        def tool_result():
            if str(get_message(send(messages, [TOOL])).get("content", "")).strip() != "ECHO_OK":
                raise ProbeError("unexpected_tool_result")
        step("tool_result", tool_result)
    else:
        results.append({"check": "tool_result", "status": "not_run", "error": None, "seconds": None})
    return {"requested_model": model, "reported_model": reported_model, "checks": results}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url", default="http://127.0.0.1:21129/v1")
    parser.add_argument("--model", required=True, help="Exact model/alias configured on the gateway")
    parser.add_argument("--timeout", type=int, default=30)
    args = parser.parse_args()
    key = os.getenv("SANDBOX_ROUTE_KEY")
    if not key and sys.stdin.isatty():
        key = getpass.getpass("Sandbox OmniRoute API key: ")
    if not key:
        print("Set SANDBOX_ROUTE_KEY in your current environment first.", file=sys.stderr)
        return 2
    if args.timeout < 1:
        parser.error("timeout must be positive")
    report = run_probe(lambda messages, tools: request_json(args.base_url, key, args.model, messages, args.timeout, tools), args.model)
    print(json.dumps(report, indent=2))
    return int(any(row["status"] != "pass" for row in report["checks"]))


if __name__ == "__main__":
    raise SystemExit(main())
