"""Optional OpenAI-compatible chat-completions bridge. No secrets in command arguments."""
import argparse
import json
import os
import sys
import time
from pathlib import Path
if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from scripts.core.usage_accounting import account, record
from urllib.parse import urlparse
from urllib.request import Request, urlopen

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--endpoint-env", required=True)
    p.add_argument("--key-env", required=True)
    p.add_argument("--model", required=True)
    p.add_argument("--max-tokens", type=int, default=4096)
    p.add_argument('--usage-ledger')
    p.add_argument('--input-usd-per-million')
    p.add_argument('--output-usd-per-million')
    a = p.parse_args()
    started = time.monotonic()
    if a.usage_ledger:
        account({'prompt_tokens':0,'completion_tokens':0},a.input_usd_per_million,a.output_usd_per_million)
    try:
        endpoint, key = os.environ[a.endpoint_env], os.environ[a.key_env]
        u = urlparse(endpoint)
        if u.scheme != "https" or not u.hostname or u.username or u.password or u.fragment:
            raise ValueError("HTTPS provider endpoint required")
        if not 1 <= a.max_tokens <= 32768:
            raise ValueError("max tokens out of range")
        obj = json.load(sys.stdin)
        body = json.dumps({"model": a.model, "messages":[{"role":"system","content":obj["system"]},{"role":"user","content":obj["user"]}],
                           "max_tokens": a.max_tokens}).encode()
        req = Request(endpoint, data=body, headers={"Authorization":"Bearer "+key,"Content-Type":"application/json"}, method="POST")
        # Do not follow redirects that might forward credentials or task contents.
        from urllib.request import build_opener, HTTPRedirectHandler
        class NoRedirect(HTTPRedirectHandler):
            def redirect_request(self, *args, **kwargs):
                return None
        with build_opener(NoRedirect()).open(req, timeout=90) as response:
            raw = response.read(2000001)
        if len(raw) > 2000000:
            raise ValueError("oversized response")
        response_obj = json.loads(raw)
        if a.usage_ledger:
            record(a.usage_ledger, dict(account(response_obj.get("usage"),a.input_usd_per_million,a.output_usd_per_million),model=a.model,seconds=time.monotonic()-started))
        answer = response_obj["choices"][0]["message"]["content"]
        if not isinstance(answer, str) or not answer.strip():
            raise ValueError("missing text")
        print(answer)
        return 0
    except Exception as exc:
        # Avoid dumping request, secret, raw provider payload or private prompt.
        print("provider failed: " + type(exc).__name__, file=sys.stderr)
        return 1
if __name__ == "__main__":
    raise SystemExit(main())
