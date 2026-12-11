export const MAX_IMAGE_BYTES = 8 * 1024 * 1024;
export const IMAGE_TYPES = ["image/jpeg", "image/png", "image/webp"];

export type Task = "merger" | "morphology" | "field";
export type FieldDetection = {
  id: number;
  box: [number, number, number, number];
  label: string;
  score: number;
  matches: { label: string; score: number }[];
};
export type Prediction =
  | { label: "Merging" | "Round smooth"; mergerScore: number }
  | { label: string; matches: { label: string; score: number }[] }
  | { width: number; height: number; detections: FieldDetection[] };

export const GALAXY_DESCRIPTIONS: Record<string, string> = {
  "Disturbed": "Asymmetric galaxy showing tidal disruption or irregular structure.",
  "Merging": "Two or more galaxies actively colliding or sharing tidal tails.",
  "Round smooth": "Nearly spherical elliptical galaxy with a smooth, featureless glow.",
  "In-between smooth": "Oval elliptical galaxy between round and cigar-shaped.",
  "Cigar-shaped smooth": "Highly elongated smooth elliptical galaxy without spiral arms.",
  "Barred spiral": "Spiral galaxy with a bright central bar of stars feeding its arms.",
  "Unbarred tight spiral": "Spiral galaxy with tightly wound arms around a central bulge.",
  "Unbarred loose spiral": "Open spiral galaxy with loosely wound, prominent arms.",
  "Edge-on without bulge": "Flat disk galaxy seen side-on with little or no central bulge.",
  "Edge-on with bulge": "Disk galaxy viewed side-on with a bright, rounded central bulge.",
};

export async function classify(image: Blob, task: Task): Promise<Prediction> {
  const response = await fetch(`/api/predict?task=${task}`, { method: "POST", body: image });
  const result = await response.json();
  if (!response.ok) throw new Error(result.error || "Could not classify this image.");
  return result as Prediction;
}
