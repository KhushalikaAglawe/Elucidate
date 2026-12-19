import { defineConfig } from "vite";
import { fileURLToPath } from "node:url";

const page = (name) =>
  fileURLToPath(new URL(name, import.meta.url));

export default defineConfig({
  server: {
    port: 5173,
    strictPort: true,
    proxy: {
      "/api": {
        target: "http://127.0.0.1:8000",
        changeOrigin: true,
        rewrite: (path) => path.replace(/^\/api/, ""),
      },
    },
  },

  build: {
    rollupOptions: {
      input: {
        dashboard: page("./index.html"),
        campaign: page("./campaign-workspace.html"),
        intake: page("./candidate-intake.html"),
        intelligence: page("./candidate-intelligence.html"),
        simulator: page("./hiring-simulator.html"),
        publishing: page("./reports-publishing.html"),
      },
    },
  },
});
