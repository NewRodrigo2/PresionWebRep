import type { LinksFunction, MetaFunction } from "react-router";
import type { ReactNode } from "react";
import { Links, Meta, Outlet, Scripts, ScrollRestoration } from "react-router";
import { ServiceWorkerPrompt } from "./components/ServiceWorkerPrompt";
import baseStyles from "./styles/base.css?url";

export const links: LinksFunction = () => [{ rel: "stylesheet", href: baseStyles }];
export const meta: MetaFunction = () => [
  { title: "PresionWeb — Registro del paciente" },
  { name: "description", content: "Registra y consulta tus mediciones de presión arterial." },
  { name: "theme-color", content: "#0f4c81" },
];

export function Layout({ children }: { children: ReactNode }) {
  return (
    <html lang="es-MX">
      <head>
        <meta charSet="utf-8" />
        <meta name="viewport" content="width=device-width, initial-scale=1" />
        <link rel="manifest" href="/manifest.webmanifest" />
        <link rel="icon" href="/icon.svg" type="image/svg+xml" />
        <Meta />
        <Links />
      </head>
      <body>
        {children}
        <ScrollRestoration />
        <Scripts />
      </body>
    </html>
  );
}

export function HydrateFallback() {
  return <main className="loading-shell">Preparando PresionWeb…</main>;
}

export default function App() {
  return (
    <>
      <Outlet />
      <ServiceWorkerPrompt />
    </>
  );
}
