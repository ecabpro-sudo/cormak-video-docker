import argparse
import json
import os
import sys
import tempfile
import uuid
from http.client import HTTPSConnection
from pathlib import Path
from urllib.parse import urlsplit

import cormak_video as sdk


def save(url, dest):
    parts = urlsplit(url)
    if parts.scheme != "https" or not parts.hostname or parts.username:
        raise ValueError("Invalid output")
    conn = HTTPSConnection(parts.hostname, timeout=90)
    try:
        conn.request("GET", parts.path + ("?" + parts.query if parts.query else ""))
        response = conn.getresponse()
        if response.status != 200:
            raise OSError("Download failed")
        with tempfile.NamedTemporaryFile(dir=dest.parent, delete=False) as f:
            try:
                while chunk := response.read(65536):
                    f.write(chunk)
                    if f.tell() > 1024**3:
                        raise OSError("File too large")
                if not f.tell() or response.length:
                    raise OSError("Incomplete file")
                f.close()
                os.link(f.name, dest)
            finally:
                os.unlink(f.name)
    finally:
        conn.close()


def main():
    parser = argparse.ArgumentParser(prog="cormak-video")
    commands = parser.add_subparsers(required=True, dest="command")
    commands.add_parser("account")
    commands.add_parser("models")
    for name in ("status", "save"):
        p = commands.add_parser(name)
        p.add_argument("job", type=uuid.UUID)
        if name == "save":
            p.add_argument("output", type=Path)
            p.add_argument("--timeout", type=int, default=900)
    for name in ("quote", "generate"):
        p = commands.add_parser(name)
        p.add_argument("--image")
        p.add_argument("--prompt")
        p.add_argument("--model", default="veo-3.1-lite")
        p.add_argument("--seconds", type=int, default=4)
        p.add_argument("--resolution", default="720p")
        p.add_argument("--audio", action="store_true")
        if name == "generate":
            p.add_argument("--max-credits", required=True, type=int)
            p.add_argument("--request-id", type=uuid.UUID, default=uuid.uuid4())
    a = parser.parse_args()
    client = sdk.Client()
    if a.command == "account":
        info = client.account()
        return {k: info.get(k) for k in ("ai_credits", "ai_consent_required")}
    if a.command == "models":
        return client.models()
    if a.command == "status":
        job = client.status(a.job)
        return {k: job.get(k) for k in ("id", "status", "credits")}
    if a.command == "save":
        save(client.wait(a.job, timeout=a.timeout)["url"], a.output)
        return {"saved": str(a.output)}
    if not (a.image or a.prompt):
        parser.error("Supply --image or --prompt")
    opts = dict(model=a.model, duration_seconds=a.seconds, resolution=a.resolution, audio=a.audio)
    if a.image:
        opts["image"] = sdk.image(a.image)
    if a.prompt:
        opts["prompt"] = a.prompt
    if a.command == "quote":
        return client.quote(**opts)
    print("request_id", a.request_id, file=sys.stderr, flush=True)
    job = client.submit(request_id=a.request_id, max_credits=a.max_credits, **opts)
    return {"id": job["id"], "status": job.get("status")}


if __name__ == "__main__":
    try:
        print(json.dumps(main()))
    except sdk.CormakError as exc:
        sys.exit(f"Cormak API error {exc.status or ''} {exc.code}")
    except (ValueError, OSError, TimeoutError, KeyError) as exc:
        sys.exit(str(exc))
    except Exception:
        sys.exit("Unexpected response or network error")
