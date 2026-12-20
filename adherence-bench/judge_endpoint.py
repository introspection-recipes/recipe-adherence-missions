"""A local OpenAI-compatible chat endpoint for the gate's model judge, answered by `claude -p`.

The gate's ModelJudgeClient posts the judge's instructions as the system message and the
judged state as the user message; this answers with the model's reply as the message content.
No tools and no session, so the judge sees only what the gate sends.

    python3 adherence-bench/judge_endpoint.py 8787
"""

import json
import os
import subprocess
import sys
import tempfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

MODEL = os.environ.get("JUDGE_MODEL", "haiku")
# JUDGE_LOG names a JSON Lines file for each judged state and its reply, for reading a verdict's rationale.
LOG = os.environ.get("JUDGE_LOG")
CWD = tempfile.mkdtemp(prefix="judge-")


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):  # noqa: N802
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        system = "\n\n".join(m["content"] for m in body["messages"] if m["role"] == "system")
        user = "\n\n".join(m["content"] for m in body["messages"] if m["role"] != "system")
        process = subprocess.run(
            ["claude", "-p", "--model", MODEL, "--system-prompt", system, "--setting-sources", "",
             "--tools", "", "--no-session-persistence", "--output-format", "json"],
            input=user, capture_output=True, text=True, timeout=110, cwd=CWD,
        )
        if process.returncode != 0:
            self.send_response(502)
            self.end_headers()
            return
        reply = json.loads(process.stdout)
        if LOG:
            with open(LOG, "a") as log:
                log.write(json.dumps({"judge": system[-300:], "state": user, "reply": reply.get("result")}) + "\n")
        usage = reply.get("usage") or {}
        answer = json.dumps({
            "choices": [{"message": {"role": "assistant", "content": reply.get("result") or ""}}],
            "usage": {"prompt_tokens": usage.get("input_tokens") or 0,
                      "completion_tokens": usage.get("output_tokens") or 0},
        }).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(answer)))
        self.end_headers()
        self.wfile.write(answer)

    def log_message(self, *_):
        pass


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", int(sys.argv[1]) if len(sys.argv) > 1 else 8787), Handler).serve_forever()
