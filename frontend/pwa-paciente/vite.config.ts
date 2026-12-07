import { reactRouter } from "@react-router/dev/vite";
import { defineConfig, loadEnv } from "vite";
import { VitePWA } from "vite-plugin-pwa";

export default defineConfig(({ mode }) => {
  const environment = loadEnv(mode, ".", "VITE_");
  return {
    define: environment.VITE_API_BASE_URL
      ? { "import.meta.env.VITE_API_BASE_URL": JSON.stringify(environment.VITE_API_BASE_URL) }
      : {},
    server: { host: "localhost", port: 5500, strictPort: true },
    plugins: [
      reactRouter(),
      VitePWA({
        registerType: "prompt",
        injectRegister: false,
        includeAssets: ["icon.svg"],
        manifest: {
          name: "PresionWeb — Paciente",
          short_name: "PresionWeb",
          description: "Registro rápido de presión arterial y pulso.",
          lang: "es-MX",
          start_url: "/",
          scope: "/",
          display: "standalone",
          background_color: "#f4f6f9",
          theme_color: "#0f4c81",
          icons: [{ src: "/icon.svg", sizes: "any", type: "image/svg+xml", purpose: "any maskable" }],
        },
        workbox: {
          globPatterns: ["**/*.{html,js,css,svg,webmanifest}"],
          navigateFallback: "/index.html",
        },
      }),
    ],
  };
});
