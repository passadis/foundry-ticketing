import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";
// Local dev proxies /chat, /tickets, /healthz to the api service so the
// frontend always calls same-origin relative paths — no CORS config needed
// in dev, and it mirrors how the production nginx container proxies the
// same paths to the api's internal ACA ingress (see nginx.conf.template).
export default defineConfig({
    plugins: [react()],
    server: {
        port: 5173,
        proxy: {
            "/chat": "http://localhost:8000",
            "/tickets": "http://localhost:8000",
            "/healthz": "http://localhost:8000",
        },
    },
});
