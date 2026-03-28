import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";
import { readFileSync } from "fs";
import { resolve } from "path";

const { version } = JSON.parse(
  readFileSync(resolve(__dirname, "package.json"), "utf-8")
);

export default defineConfig({
  plugins: [react(), tailwindcss()],
  define: {
    __APP_VERSION__: JSON.stringify(version),
  },
  server: {
    host: "0.0.0.0", // required for Docker networking
    port: 5173,
    proxy: {
      // Forward all /api requests to the backend container in dev.
      // In production, FastAPI serves everything from a single container.
      "/api": {
        target: "http://backend:8000",
        changeOrigin: true,
      },
    },
  },
});
