# Handling MAGI-2.5 tasks

- Run the client on a server. Keep `POYO_API_KEY` out of browser code, logs, JSON request files and version control.
- Use media you have permission to share. Check that the service can fetch the files without a login and keep them available until the job ends.
- Store `data.task_id` as soon as submission succeeds. After a network interruption, [check the saved task](../curl/generate.md) before submitting again. Another POST can create a second charge.
- The Python and Node.js examples make at most 180 status requests, waiting ten seconds between attempts. Stopping the client leaves the remote task running. For event-driven processing, set a public HTTPS `callback_url` alongside `model` and `input`. Verify the task through the status endpoint before processing the result.
- Save the finished MP4 to your own storage promptly. Measure its playback length before editing a timeline. For an extension, keep the original clip and join the returned segment at the requested end.

See the [API reference](https://docs.poyo.ai/api-manual/video-series/magi-2-5?utm_source=github&utm_medium=social&utm_campaign=magi-2-5-launch) for the input rules and output format.
