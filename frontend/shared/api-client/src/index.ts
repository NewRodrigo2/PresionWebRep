export type UserRole = "PACIENTE" | "MEDICO" | "ADMIN";
export type ReadingState = "VERDE" | "AMARILLO" | "ROJO" | "SIN_CLASIFICAR";

export interface ApiErrorBody {
  error?: { code?: string; message?: string; details?: unknown[] };
  detail?: string | { msg?: string }[];
}

export class ApiClientError extends Error {
  constructor(
    message: string,
    readonly status: number,
    readonly code?: string,
  ) {
    super(message);
    this.name = "ApiClientError";
  }
}

const SESSION_KEY = "presionweb_access_token";
let apiBaseUrl = "http://localhost:8000/api/v1";

export function configureApiClient(baseUrl?: string): void {
  apiBaseUrl = (baseUrl || apiBaseUrl).replace(/\/$/, "");
}

export function getAccessToken(): string | null {
  return typeof window === "undefined" ? null : window.sessionStorage.getItem(SESSION_KEY);
}

export function setAccessToken(token: string): void {
  if (typeof window !== "undefined") window.sessionStorage.setItem(SESSION_KEY, token);
}

export function clearSession(): void {
  if (typeof window !== "undefined") {
    window.sessionStorage.removeItem(SESSION_KEY);
    window.dispatchEvent(new CustomEvent("presionweb:session-expired"));
  }
}

function errorMessage(payload: ApiErrorBody): string {
  if (payload.error?.message) return payload.error.message;
  if (typeof payload.detail === "string") return payload.detail;
  if (Array.isArray(payload.detail) && payload.detail[0]?.msg) return payload.detail[0].msg;
  return "No se pudo completar la solicitud.";
}

export async function apiRequest<T>(path: string, options: RequestInit = {}): Promise<T> {
  const headers = new Headers(options.headers);
  if (options.body && !headers.has("Content-Type")) headers.set("Content-Type", "application/json");
  const token = getAccessToken();
  if (token) headers.set("Authorization", `Bearer ${token}`);

  let response: Response;
  try {
    response = await fetch(`${apiBaseUrl}${path}`, { ...options, headers });
  } catch {
    throw new ApiClientError("No se pudo conectar con PresionWeb. Revisa tu conexión e inténtalo de nuevo.", 0);
  }

  if (response.status === 204) return undefined as T;
  const payload = (await response.json().catch(() => ({}))) as ApiErrorBody & T;
  if (!response.ok) {
    if (response.status === 401 && token) clearSession();
    throw new ApiClientError(errorMessage(payload), response.status, payload.error?.code);
  }
  return payload;
}

export interface SessionResponse {
  access_token: string;
  token_type: "bearer";
  rol: UserRole;
  nombre_completo: string;
}

export interface Reading {
  id: number;
  paciente_id: number;
  fecha_hora: string;
  creado_en: string;
  zona_horaria_registro: string;
  sistolica: number;
  diastolica: number;
  pulso: number;
  estado: ReadingState;
  comentarios: string | null;
  origen: string;
}

export interface ReadingCreate {
  sistolica: number;
  diastolica: number;
  pulso: number;
  zona_horaria_registro: string;
  comentarios?: string | null;
}

export interface TokenRequestStatus {
  solicitud: { id: number; estado: "PENDIENTE" | "RESUELTA" } | null;
  estado_token: "ACTIVO" | "REVOCADO" | "VENCIDO";
  vence_en: string | null;
}

export interface WebAuthnOptionsResponse {
  challenge_id: string;
  publicKey: Record<string, unknown>;
  proposito?: "ALTA" | "RECUPERACION";
}

export interface WebAuthnCredentialPayload {
  id: string;
  rawId: string;
  type: "public-key";
  response: Record<string, string | null>;
}
