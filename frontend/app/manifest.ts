import type { MetadataRoute } from "next";

export default function manifest(): MetadataRoute.Manifest {
  return {
    name: "AI Intraday Trading Assistant",
    short_name: "AITA",
    description: "Probability-first intraday trading assistant.",
    start_url: "/",
    display: "standalone",
    background_color: "#f7f3ea",
    theme_color: "#10231f",
    orientation: "portrait",
    icons: [
      {
        src: "/icon.svg",
        sizes: "any",
        type: "image/svg+xml"
      }
    ]
  };
}
