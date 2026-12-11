import type { Task } from "./classifier";

export type Example = {
  name: string;
  image: string;
  credit: { name: string; url: string };
};

const legacy = { name: "DESI Legacy Surveys", url: "https://www.legacysurvey.org/acknowledgment/" };
const galaxy10 = { name: "Galaxy10 DECaLS", url: "https://zenodo.org/records/10845026" };
const deepField = { name: "Deep-field cluster", url: "https://www.legacysurvey.org/" };

export const examples: Record<Task, Example[]> = {
  merger: [
    { name: "NGC 2623", image: "/examples/ngc2623.jpg", credit: legacy },
    { name: "NGC 1132", image: "/examples/ngc1132.jpg", credit: legacy },
  ],
  morphology: [
    { name: "Round smooth", image: "/examples/galaxy10-2945.png", credit: galaxy10 },
    { name: "Barred spiral", image: "/examples/galaxy10-7944.png", credit: galaxy10 },
    { name: "Edge-on disk", image: "/examples/galaxy10-14450.png", credit: galaxy10 },
  ],
  field: [
    { name: "Deep field cluster", image: "/examples/deep-field.jpg", credit: deepField },
  ],
};
