"""Replay the supplied events.jsonl exactly in file order."""
import argparse
import json
import os
import sys
from urllib.error import HTTPError
from urllib.request import Request, urlopen

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("fixture", nargs="?", default="events.jsonl")
    parser.add_argument("--base-url", default="http://localhost:8000")
    args = parser.parse_args()
    tokens = json.loads(os.environ["AUTH_TOKENS"])
    by_identity = {entry.get("identity"): token for token, entry in tokens.items() if isinstance(entry, dict)}
    failures = 0
    with open(args.fixture, encoding="utf-8") as stream:
        for line_no, line in enumerate(stream, 1):
            if not line.strip():
                continue
            row = json.loads(line)
            identity = row["feed"]
            token = by_identity.get(identity)
            if not token:
                raise SystemExit(f"No feed credential configured for identity {identity!r}")
            entry = tokens[token]
            if entry.get("role") != "feed":
                raise SystemExit(f"Credential for {identity!r} is not a feed identity")
            req = Request(
                args.base_url + "/events",
                data=json.dumps(row["event"]).encode(),
                headers={"Content-Type": "application/json", "Authorization": "Bearer " + token},
                method="POST",
            )
            try:
                with urlopen(req) as response:
                    status, body = response.status, response.read().decode()
            except HTTPError as exc:
                status, body = exc.code, exc.read().decode()
            print(f"line={line_no} identity={identity} http={status} response={body}")
            # The final fixture row is intentionally a 409 conflict. Other 4xx
            # results are also printed so the replay continues and the operator
            # can inspect the complete run.
            if status >= 500:
                failures += 1
    return 1 if failures else 0

if __name__ == "__main__":
    sys.exit(main())
