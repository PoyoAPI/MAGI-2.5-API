import { readFile } from "node:fs/promises";
import { setTimeout as sleep } from "node:timers/promises";

const key = process.env.POYO_API_KEY?.trim();
const defaultFile = new URL("../payloads/reference-to-video.json", import.meta.url);

async function request(path, payload) {
  const response = await fetch(`https://api.poyo.ai/api/generate/${path}`, {
    method: payload === undefined ? "GET" : "POST",
    headers: { Authorization: `Bearer ${key}`, "Content-Type": "application/json" },
    body: JSON.stringify(payload),
    redirect: "error",
    signal: AbortSignal.timeout(60_000),
  });
  if (!response.ok) throw new Error(`HTTP ${response.status} on ${path}`);
  const body = await response.json();
  if (body.code !== 200) throw new Error(`PoYo code ${body.code} on ${path}`);
  return body.data;
}

async function main() {
  if (!key) throw new Error("Set POYO_API_KEY in your environment before running this example.");
  const payload = JSON.parse(await readFile(process.argv[2] ?? defaultFile, "utf8"));
  const task = await request("submit", payload);
  if (!task?.task_id) throw new Error("Missing data.task_id. Check task history before retrying.");
  console.error(`Task ID: ${task.task_id}`);

  for (let attempt = 0; attempt < 180; attempt++) {
    if (attempt > 0) await sleep(10_000);
    const data = await request(`status/${encodeURIComponent(task.task_id)}`);
    if (data?.status === "finished") {
      const url = data.files?.[0]?.file_url;
      if (!url) throw new Error("Finished without a video URL.");
      console.log(url);
      return;
    }
    if (data?.status === "failed") throw new Error(data.error_message || "Task failed.");
    if (!["not_started", "running"].includes(data?.status)) throw new Error("Unknown task status.");
  }
  throw new Error("Polling stopped. Check the existing task ID before submitting again.");
}

await main().catch((error) => {
  console.error(error.message);
  process.exitCode = 1;
});
