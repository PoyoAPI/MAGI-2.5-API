"""Submit one MAGI-2.5 request and print the finished MP4 URL."""

import json
import os
import sys
import time
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request, urlopen

DEFAULT_FILE = Path(__file__).resolve().parents[1] / "payloads" / "reference-to-video.json"


def request(path, key, payload=None):
    req = Request(
        f"https://api.poyo.ai/api/generate/{path}",
        data=json.dumps(payload).encode("utf-8") if payload is not None else None,
        headers={"Content-Type": "application/json"},
    )
    req.add_unredirected_header("Authorization", f"Bearer {key}")
    with urlopen(req, timeout=60) as response:
        body = json.load(response)
    if body.get("code") != 200:
        raise RuntimeError(f"PoYo code {body.get('code')} on {path}")
    return body.get("data") or {}


def main():
    key = os.environ.get("POYO_API_KEY", "").strip()
    if not key:
        sys.exit("Set POYO_API_KEY in your environment before running this example.")
    filename = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_FILE
    payload = json.loads(filename.read_text(encoding="utf-8"))
    task_id = request("submit", key, payload).get("task_id")
    if not task_id:
        sys.exit("Missing data.task_id. Check task history before retrying.")
    print(f"Task ID: {task_id}", file=sys.stderr, flush=True)

    for attempt in range(180):
        if attempt:
            time.sleep(10)
        data = request(f"status/{quote(task_id, safe='')}", key)
        status = data.get("status")
        if status == "finished":
            files = data.get("files")
            if not files or not files[0].get("file_url"):
                sys.exit("Finished without a video URL.")
            print(files[0]["file_url"])
            return
        if status == "failed":
            sys.exit(data.get("error_message") or "Task failed.")
        if status not in ("not_started", "running"):
            sys.exit("Unknown task status.")
    sys.exit("Polling stopped. Check the existing task ID before submitting again.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, RuntimeError) as error:
        sys.exit(str(error))
