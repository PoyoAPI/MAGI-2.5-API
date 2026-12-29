# Submit and check a MAGI-2.5 task with cURL

Run these commands in Bash from the repository root with [POYO_API_KEY set](../README.md). Each POST creates a billable task. If you already have a task ID, skip to the GET request.

## Submit once

Choose a file in [payloads](../payloads). The default below requests four seconds with image, video and audio references for 64 credits.

```bash
payload=payloads/reference-to-video.json
curl --silent --show-error --fail-with-body --max-time 60 \
  -H "Authorization: Bearer ${POYO_API_KEY:?Set POYO_API_KEY first}" \
  -H "Content-Type: application/json" \
  --data-binary "@$payload" \
  https://api.poyo.ai/api/generate/submit
```

Check both the HTTP status and the JSON response. When `code` is `200`, save `data.task_id`. An API error can arrive over HTTP 200. Read `error.message` before changing the request.

## Check the same task

```bash
read -rp "Task ID: " task_id
curl --silent --show-error --fail-with-body --max-time 60 \
  -H "Authorization: Bearer ${POYO_API_KEY:?Set POYO_API_KEY first}" \
  "https://api.poyo.ai/api/generate/status/${task_id:?Enter a task ID}"
```

When `code` is `200`, inspect `data.status`. For `not_started` or `running`, wait ten seconds and repeat only the GET command. For `finished`, download `data.files[0].file_url`. For `failed`, inspect `data.error_message` and stop polling. See the [status response schema](https://docs.poyo.ai/api-manual/task-management/status?utm_source=github&utm_medium=social&utm_campaign=magi-2-5-launch).
