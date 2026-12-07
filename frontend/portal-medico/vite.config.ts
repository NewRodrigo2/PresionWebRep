import { reactRouter } from "@react-router/dev/vite";
import { defineConfig, loadEnv } from "vite";

export default defineConfig(({ mode }) => {
  const environment = loadEnv(mode, ".", "VITE_");
  return {
    define: environment.VITE_API_BASE_URL
      ? { "import.meta.env.VITE_API_BASE_URL": JSON.stringify(environment.VITE_API_BASE_URL) }
      : {},
    plugins: [reactRouter()],
  };
});
