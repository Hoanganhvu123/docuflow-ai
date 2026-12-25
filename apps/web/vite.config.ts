import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";
import path from "path";

export default defineConfig({
  plugins: [react(), tailwindcss()],
  resolve: {
    alias: {
      "@docuflow-ai/ui": path.resolve(__dirname, "../../packages/ui/src"),
      "@docuflow-ai/shared-schemas": path.resolve(__dirname, "../../packages/shared-schemas/src"),
    },
  },
  server: {
    port: 5175,
    proxy: {
      "/api": { target: "http://127.0.0.1:8200", changeOrigin: true },
    },
  },
  build: { outDir: "dist", emptyOutDir: true },
});
