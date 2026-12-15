"""Shared opt-in model transport for text planning and image review."""
import json
import os
import urllib.request
from urllib.parse import urlsplit
from .core import parse_json


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def client(consent, opener=None):
    if consent is not True:
        raise ValueError("Explicit consent required before sending research content")
    model = os.environ.get("PAPERFIG_MODEL", "").strip()
    base = os.environ.get("PAPERFIG_BASE_URL", "https://api.openai.com/v1").rstrip("/")
    key = os.environ.get("PAPERFIG_API_KEY") or os.environ.get("OPENAI_API_KEY")
    url = urlsplit(base)
    if (not model or not url.hostname or url.username or url.password
            or url.query or url.fragment
            or not (url.scheme == "https" or
                    (url.scheme == "http" and url.hostname in ("localhost", "127.0.0.1")))):
        raise ValueError("Configure PAPERFIG_MODEL and HTTPS or loopback provider")
    if url.hostname == "api.openai.com" and not key:
        raise ValueError("Configure PAPERFIG_API_KEY or OPENAI_API_KEY")
    send = opener or urllib.request.build_opener(NoRedirect()).open
    headers = {"Content-Type":"application/json"}
    if key:
        headers["Authorization"] = "Bearer " + key

    def request(system, content, timeout=120):
        payload = {"model":model, "messages":[{"role":"system", "content":system},
                    {"role":"user", "content":content}],
                   "response_format":{"type":"json_object"}}
        req = urllib.request.Request(base + "/chat/completions",
                                     data=json.dumps(payload).encode(), headers=headers, method="POST")
        try:
            with send(req, timeout=timeout) as response:
                raw = response.read(1_000_001)
            if len(raw) > 1_000_000:
                raise ValueError("model response too large")
            return parse_json(parse_json(raw)["choices"][0]["message"]["content"])
        except (OSError, KeyError, IndexError, TypeError, ValueError):
            raise ValueError("Configured model provider failed or returned invalid JSON") from None
    return model, request
