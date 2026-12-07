import type { LinksFunction, MetaFunction } from "react-router";
import type { ReactNode } from "react";
import { Links, Meta, Outlet, Scripts, ScrollRestoration } from "react-router";
import baseStyles from "./styles/base.css?url";

export const links: LinksFunction = () => [{ rel: "stylesheet", href: baseStyles }];
export const meta: MetaFunction = () => [
  { title: "Portal médico — PresionWeb" },
  { name: "description", content: "Seguimiento de lecturas de presión arterial." },
];

export function Layout({ children }: { children: ReactNode }) {
  return (
    <html lang="es-MX">
      <head>
        <meta charSet="utf-8" />
        <meta name="viewport" content="width=device-width, initial-scale=1" />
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
  return <main className="loading-shell">Preparando el portal médico…</main>;
}

export default function App() {
  return <Outlet />;
}
