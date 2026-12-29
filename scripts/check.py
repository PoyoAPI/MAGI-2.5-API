"""Validate the six bundled examples offline. No task is submitted."""

import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIMITS = {"image_urls": 2, "reference_image_urls": 10,
          "reference_video_urls": 5, "reference_audio_urls": 5}
FIELDS = set(LIMITS) | {"prompt", "duration", "resolution", "seed", "generate_audio",
                        "aspect_ratio", "video_url", "extension_mode"}
MODES = {"text-to-video", "first-last-frame", "reference-to-video", "edit",
         "extend-forward", "extend-backward"}


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def check_payload(path):
    body = json.loads(path.read_text(encoding="utf-8"))
    require(set(body) == {"model", "input"} and body["model"] == "magi-2.5", "Invalid envelope")
    data = body["input"]
    require(set(data) <= FIELDS, "Unknown input field")
    prompt = data.get("prompt")
    require(isinstance(prompt, str) and 1 <= len(prompt.strip()) <= 15000, "Invalid prompt")
    require(data.get("resolution", "1080p") == "1080p", "Invalid resolution")
    require(type(data.get("generate_audio", True)) is bool, "Invalid generate_audio")
    seed = data.get("seed", 0)
    require(type(seed) is int and 0 <= seed <= 4294967295, "Invalid seed")
    seconds = data.get("duration", 5)
    require(type(seconds) is int and 4 <= seconds <= 30, "Invalid duration")

    urls = []
    for field, limit in LIMITS.items():
        if field in data:
            items = data[field]
            require(isinstance(items, list) and 1 <= len(items) <= limit, f"Invalid {field}")
            urls.extend(items)

    frames = "image_urls" in data
    references = any(field.startswith("reference_") for field in data)
    source = "video_url" in data
    require(sum((frames, references, source)) <= 1, "Conflicting media groups")
    ratios = {"auto"} if frames or source else {"auto", "16:9", "9:16", "1:1", "4:3", "3:4", "21:9"}
    require(data.get("aspect_ratio", "auto") in ratios, "Invalid aspect ratio")
    require(source or "extension_mode" not in data, "Extension needs a video_url")

    if source:
        urls.append(data["video_url"])
        if "extension_mode" in data:
            require(data["extension_mode"] in ("forward", "backward"), "Invalid direction")
            mode = "extend-" + data["extension_mode"]
        else:
            require("duration" not in data, "Omit duration for edits")
            mode = "edit"
    elif frames:
        require(len(data["image_urls"]) == 2, "This example needs both frames")
        mode = "first-last-frame"
    elif references:
        mode = "reference-to-video"
    else:
        mode = "text-to-video"
    require(path.stem == mode, f"Expected the {mode} filename")
    for url in urls:
        require(url.startswith("https://storage.poyo.ai/models/magi-2-5/examples/"), "Unexpected media URL")


def main():
    os.chdir(ROOT)
    paths = sorted(Path("payloads").glob("*.json"))
    require({p.stem for p in paths} == MODES, "Expected six example files")
    for path in paths:
        print(f"Checking {path}", flush=True)
        check_payload(path)
    json.loads(Path("node/package.json").read_text(encoding="utf-8"))
    subprocess.run(["node", "--check", "node/index.mjs"], check=True)
    subprocess.run([sys.executable, "-m", "py_compile", "python/generate.py", __file__], check=True)

    env = os.environ.copy()
    env.pop("POYO_API_KEY", None)
    for command in (["node", "node/index.mjs"], [sys.executable, "python/generate.py"]):
        result = subprocess.run(command, env=env, capture_output=True, text=True, timeout=10)
        require(result.returncode != 0 and "Set POYO_API_KEY" in result.stderr,
                f"{command[1]} must explain how to set the key")
    print("Offline checks passed.")


if __name__ == "__main__":
    main()
