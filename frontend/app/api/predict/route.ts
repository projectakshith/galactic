import { MAX_IMAGE_BYTES } from "../../../lib/classifier";

export const runtime = "nodejs";

export async function POST(request: Request) {
  const task = new URL(request.url).searchParams.get("task") ?? "merger";
  if (task !== "merger" && task !== "morphology" && task !== "field") {
    return Response.json({ error: "Choose a supported classifier." }, { status: 400 });
  }
  if (!request.body) return Response.json({ error: "Choose an image first." }, { status: 400 });

  const reader = request.body.getReader();
  const chunks: Uint8Array[] = [];
  let size = 0;

  try {
    while (true) {
      const { done, value } = await reader.read();
      if (done) break;
      size += value.byteLength;
      if (size > MAX_IMAGE_BYTES) {
        await reader.cancel();
        return Response.json({ error: "Choose an image under 8 MB." }, { status: 413 });
      }
      chunks.push(value);
    }

    const backend = process.env.GALACTIC_API_URL ?? "http://127.0.0.1:8000";
    const target = new URL("/predict", backend);
    target.searchParams.set("task", task);
    const prediction = await fetch(target, {
      method: "POST",
      body: new Uint8Array(Buffer.concat(chunks, size)),
      signal: AbortSignal.timeout(20_000),
    });
    const result = await prediction.json();
    if (prediction.status === 413 || prediction.status === 422) {
      return Response.json({ error: result.detail }, { status: prediction.status });
    }
    if (!prediction.ok) throw new Error("Prediction backend failed.");
    return Response.json(result);
  } catch {
    return Response.json({ error: "The classifier is unavailable. Try again shortly." }, { status: 502 });
  } finally {
    reader.releaseLock();
  }
}
