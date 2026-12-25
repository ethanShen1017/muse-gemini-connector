#!/usr/bin/env python3
"""Minimal Gemini API client.

Usage:
  export GEMINI_API_KEY="your-key"
  python3 gemini.py models
  python3 gemini.py ask [--model MODEL] [PROMPT...]   # prompt from stdin if omitted
"""
import argparse
import json
import os
import sys
import urllib.error
import urllib.request

HOST = "generativelanguage.googleapis.com"
BASE = f"https://{HOST}/v1beta"
DEFAULT_MODEL = "gemini-4-carbon"


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        raise RuntimeError("redirect refused, verify the endpoint")


def call(path, payload=None):
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise SystemExit("GEMINI_API_KEY environment variable is not set")
    data = json.dumps(payload).encode() if payload is not None else None
    request = urllib.request.Request(
        BASE + path,
        data=data,
        headers={
            "Content-Type": "application/json",
            "x-goog-api-key": api_key,
        },
        method="POST" if payload is not None else "GET",
    )
    try:
        with urllib.request.build_opener(NoRedirect()).open(request, timeout=180) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")[:2000]
        raise SystemExit(f"Gemini API error {e.code}: {body}")


def main():
    parser = argparse.ArgumentParser(description="Call the Gemini API")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("models", help="List models the key can reach")
    ask = sub.add_parser("ask", help="Send a text prompt")
    ask.add_argument("--model", default=DEFAULT_MODEL)
    ask.add_argument("prompt", nargs="*")
    args = parser.parse_args()

    if args.cmd == "models":
        result = call("/models?pageSize=100")
        names = [m.get("name", "") for m in result.get("models", [])]
        print(json.dumps(names, ensure_ascii=False, indent=2))
        return

    prompt = " ".join(args.prompt).strip() or sys.stdin.read().strip()
    if not prompt:
        raise SystemExit("empty prompt")
    result = call(
        f"/models/{args.model}:generateContent",
        {"contents": [{"parts": [{"text": prompt}]}]},
    )
    texts = []
    for cand in result.get("candidates", []):
        for part in cand.get("content", {}).get("parts", []):
            if "text" in part:
                texts.append(part["text"])
    print("\n".join(texts) if texts else json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
