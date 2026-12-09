import type { Metadata } from "next";
import type { ReactNode } from "react";
import "@fontsource-variable/montserrat";
import "./globals.css";

export const metadata: Metadata = {
  title: "Galactic | Galaxy classifier",
  description: "Classify telescope images as merging or round smooth galaxies.",
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
