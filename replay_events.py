"""Replay the exercise JSONL fixture in file order."""
import argparse, json, os, sys
from urllib.error import HTTPError
from urllib.request import Request, urlopen

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("fixture", nargs="?", default="events.jsonl")
    parser.add_argument("--base-url", default="http://localhost:8000")
    args = parser.parse_args()
    tokens = json.loads(os.environ["AUTH_TOKENS"])
    failures = 0
    with open(args.fixture, encoding="utf-8") as stream:
        for line_no, line in enumerate(stream, 1):
            if not line.strip(): continue
            row = json.loads(line); feed = row["feed"]
            company = feed.removesuffix("_feed")
            matches = [token for token, identity in tokens.items()
                       if isinstance(identity, dict)
                       and identity.get("company", "").casefold() == company.casefold()
                       and identity.get("role") == "feed"]
            if len(matches) != 1:
                raise SystemExit(f"AUTH_TOKENS must contain exactly one feed credential for company {company!r}")
            token = matches[0]
            req = Request(args.base_url + "/events", data=json.dumps(row["event"]).encode(), headers={"Content-Type":"application/json", "Authorization":"Bearer " + token}, method="POST")
            try:
                with urlopen(req) as response: status, body = response.status, response.read().decode()
            except HTTPError as exc: status, body = exc.code, exc.read().decode()
            print(f"line={line_no} http={status} response={body}")
            if status >= 500: failures += 1
    return 1 if failures else 0
if __name__ == "__main__": sys.exit(main())
