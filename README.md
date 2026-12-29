# MAGI-2.5 API examples for cURL, Python and Node.js

[![Kayaking in whitewater — open MAGI-2.5 on PoYo](https://storage.poyo.ai/models/magi-2-5/examples/t2-poster-5cc7e33ff6b1.webp?utm_source=github&utm_medium=social&utm_campaign=magi-2-5-launch)](https://poyo.ai/models/magi-2-5?utm_source=github&utm_medium=social&utm_campaign=magi-2-5-launch)

Use Sand AI’s **MAGI-2.5** through PoYo to generate 1080p video with synchronized audio, edit an existing shot or add footage at either end. Each example sends `magi-2.5` to the same API. The media fields select the mode.

[Model playground](https://poyo.ai/models/magi-2-5?utm_source=github&utm_medium=social&utm_campaign=magi-2-5-launch) · [API reference](https://docs.poyo.ai/api-manual/video-series/magi-2-5?utm_source=github&utm_medium=social&utm_campaign=magi-2-5-launch) · [Integration guide](https://poyo.ai/hub/magi-2-5-api?utm_source=github&utm_medium=social&utm_campaign=magi-2-5-launch)

## Which request should I use?

The six JSON files below cover five modes. The sample links open existing PoYo API outputs without submitting a task.

| Goal | What to send with the prompt | Request body | Sample output |
| --- | --- | --- | --- |
| Generate a shot from text | No media fields | [Text](payloads/text-to-video.json) | [30 s request with dialogue](https://storage.poyo.ai/models/magi-2-5/examples/t1-c4c8c45174f7.mp4?utm_source=github&utm_medium=social&utm_campaign=magi-2-5-launch) |
| Set the first frame or both endpoints | One or two `image_urls` in playback order | [First and last frames](payloads/first-last-frame.json) | [Silent transition](https://storage.poyo.ai/models/magi-2-5/examples/t2-5e12a450339f.mp4?utm_source=github&utm_medium=social&utm_campaign=magi-2-5-launch) |
| Guide appearance, motion or sound | One or more `reference_*` arrays | [Mixed references](payloads/reference-to-video.json) | [9:16 with audio](https://storage.poyo.ai/models/magi-2-5/examples/t3-36417f7d22e5.mp4?utm_source=github&utm_medium=social&utm_campaign=magi-2-5-launch) |
| Change an existing shot | `video_url` alone, omitting `duration` | [Edit](payloads/edit.json) | [Red helmet](https://storage.poyo.ai/models/magi-2-5/examples/kayak-s-10011b3dd320.mp4?utm_source=github&utm_medium=social&utm_campaign=magi-2-5-launch) → [yellow helmet](https://storage.poyo.ai/models/magi-2-5/examples/t4-8f5e00aebc7d.mp4?utm_source=github&utm_medium=social&utm_campaign=magi-2-5-launch) |
| Extend a shot | `video_url` and `extension_mode` | [Forward](payloads/extend-forward.json) or [backward](payloads/extend-backward.json) | [4 s forward request](https://storage.poyo.ai/models/magi-2-5/examples/t5-e5b0434bab8c.mp4?utm_source=github&utm_medium=social&utm_campaign=magi-2-5-launch) |

**Extensions return only the new segment.** Place a forward result after the source or a backward result before it. The backward request illustrates a lead-in to the same kayak clip and has no recorded output here.

## Run one example

From the repository root, choose **one** command below. Each run submits a separate billable task. The default uses the 4-second vertical reference example for **64 credits ($0.32)**. The longer text example costs $2.40.

Create a key in the [PoYo dashboard](https://poyo.ai/dashboard/api-key?utm_source=github&utm_medium=social&utm_campaign=magi-2-5-launch). Set `POYO_API_KEY` in your server environment. In Bash, enter it at a hidden prompt to keep it out of shell history.

```bash
read -rsp "PoYo API key: " POYO_API_KEY
echo
export POYO_API_KEY
```

| Client | Command |
| --- | --- |
| [Python 3.9+](python/generate.py) · standard library | `python3 python/generate.py` |
| [Node.js 22+](node/index.mjs) · built-in modules | `node node/index.mjs` |
| [cURL](curl/generate.md) | Follow the submit and status commands in the linked guide. |

Pass any request file as the first argument to switch modes, for example `node node/index.mjs payloads/extend-backward.json`. Both scripts read the environment directly. [`.env.example`](.env.example) lists the variable for tools that inject it.

The scripts submit once to `POST /api/generate/submit`, print `data.task_id` to stderr, then poll `GET /api/generate/status/{task_id}`. On success, stdout contains the MP4 URL from `data.files[0].file_url`. Save the ID so you can [resume checking a task](curl/generate.md) if polling stops.

## Request fields

The [MAGI-2.5 schema](https://docs.poyo.ai/api-manual/video-series/magi-2-5?utm_source=github&utm_medium=social&utm_campaign=magi-2-5-launch) requires a top-level `model` of `"magi-2.5"` and an `input` object. An optional top-level `callback_url` receives a POST on completion or failure. Use public HTTP or HTTPS URLs for media.

| Field inside `input` | Type and accepted values |
| --- | --- |
| `prompt` | Required string, 1–15,000 characters after trimming. |
| `duration` | Integer, 4–30 seconds, default 5. For extensions this sets the new segment length. Omit for edits. |
| `resolution` | `"1080p"` (default and only option). |
| `aspect_ratio` | Text and references accept `16:9` (default), `9:16`, `1:1`, `4:3`, `3:4`, `21:9` or `auto`. For frames, edits and extensions, omit it or use `auto` to follow the first frame or source. |
| `generate_audio` | Boolean. `true` (default) generates synchronized sound. `false` produces a silent video. |
| `seed` | Integer, 0–4294967295 inclusive. |
| `image_urls` | Array of 1–2 image URLs, opening frame first. |
| `reference_image_urls` | Array of 1–10 image URLs. |
| `reference_video_urls` | Array of 1–5 video URLs. |
| `reference_audio_urls` | Array of 1–5 audio URLs. Audio alone can guide a shot. |
| `video_url` | One source URL for editing or extension. Edits require a readable source duration of 4–30 seconds. |
| `extension_mode` | `"forward"` adds footage after the last frame. `"backward"` adds footage before the first. Both require `video_url`. Omit the field for edits. |

## What does a clip cost?

PoYo’s [pricing data](https://poyo.ai/pricing.json?utm_source=github&utm_medium=social&utm_campaign=magi-2-5-launch) lists MAGI-2.5 at **16 credits ($0.08) per second** for 1080p. Prices checked December 29, 2026 use $0.005 per credit before top-up bonuses.

| Billable seconds | Credits | USD |
| ---: | ---: | ---: |
| 4 | 64 | $0.32 |
| 5 (default) | 80 | $0.40 |
| 10 | 160 | $0.80 |
| 30 | 480 | $2.40 |

For a new shot, multiply the requested seconds by 16. For an edit, use the measured source length, including fractional seconds. The kayak source runs 4.2 seconds, so the calculation is **4.2 × 16 = 67.2 credits ($0.336)** even though the edit plays for 5.2 seconds. Extending that same source by 4 seconds in either direction costs **4 × 16 = 64 credits ($0.32)**.

## How should I write the prompt?

- **Text.** Describe the subject, then the camera move, then the sound. For a long take, give each action a time cue. Name the speaker and put the line in quotes, as in “The paddler looks into the lens and shouts ‘Made it!’ over the roar of the falls.”
- **Frames.** Describe how to get from the opening to the closing image. In the silent example, spray covers the lens while the camera changes angle.
- **References.** Give each asset a job. The portrait sets the helmet and face, the video guides the low tracking shot, and the audio sets voice and timing.
- **Edit.** Specify the change and what must stay fixed. Inspect nearby objects afterward. In the yellow helmet example the vest changed color too.
- **Extend.** Describe the action immediately after the last frame or just before the first. Match the camera speed, light and ambient sound at the cut.

## Common errors

| Symptom | Fix |
| --- | --- |
| Duration rejected | Use a whole number from 4 through 30 for a new shot or extension. Check the source length for edits. |
| Frames and references conflict | Choose `image_urls` for exact endpoints or `reference_*` arrays for guidance. Keep `video_url` separate from both groups. |
| Edit rejected with `duration` | Remove `duration` and `extension_mode` entirely. A JSON `null` direction is invalid. |
| An intended extension becomes an edit | Include an explicit `extension_mode` with the source URL. |
| Request succeeded over HTTP but no task started | Check the JSON `code` and `error.message`. Save the task ID if present before deciding whether to retry. |

See [production notes](docs/production-notes.md) for polling and file handling. Run `make check` locally with Python and Node.js for offline checks. No API key is needed.

## License

[MIT](LICENSE)
