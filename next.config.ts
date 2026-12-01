import type { NextConfig } from "next";
import path from "node:path";
const config: NextConfig = {
  output: "export",
  images: { unoptimized: true },
  turbopack: { root: path.resolve(".") },
};
export default config;
