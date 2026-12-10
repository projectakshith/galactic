export const MAX_IMAGE_BYTES = 8 * 1024 * 1024;
export const IMAGE_TYPES = ["image/jpeg", "image/png", "image/webp"];

export type Task = "merger" | "morphology";
export type Prediction =
  | { label: "Merging" | "Round smooth"; mergerScore: number }
  | { label: string; matches: { label: string; score: number }[] };

export async function classify(image: Blob, task: Task): Promise<Prediction> {
  const response = await fetch(`/api/predict?task=${task}`, { method: "POST", body: image });
  const result = await response.json();
  if (!response.ok) throw new Error(result.error || "Could not classify this image.");
  return result as Prediction;
}
