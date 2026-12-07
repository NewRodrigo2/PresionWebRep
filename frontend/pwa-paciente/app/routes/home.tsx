import { useCallback, useEffect, useState, type FormEvent } from "react";
import { ApiClientError, apiRequest, clearSession, configureApiClient, getAccessToken, setAccessToken } from "@presionweb/api-client";
import type {
  Reading,
  ReadingCreate,
  SessionResponse,
  TokenRequestStatus,
  WebAuthnCredentialPayload,
  WebAuthnOptionsResponse,
} from "@presionweb/api-client";
import type { LinksFunction, MetaFunction } from "react-router";
import styles from "./home.module.css";

configureApiClient(import.meta.env.VITE_API_BASE_URL);

export const meta: MetaFunction = () => [{ title: "Registro de lectura — PresionWeb" }];
export const links: LinksFunction = () => [];

interface ActivationFields {
  nombre: string;
  apellidos: string;
  correo: string;
  fecha_nacimiento: string;
  sexo: string;
  telefono: string;
}

type NoticeTone = "success" | "warning" | "error";
type PatientView = "registro" | "historial" | "graficas" | "cuenta";
type Period = "7d" | "30d" | "90d" | "all";

interface PatientProfile {
  usuario_id: number;
  paciente_id: number | null;
  rol: string;
  nombre_completo: string;
}

interface ChartResponse {
  periodo: Period;
  lecturas: Reading[];
}

const periods: { value: Period; label: string; days: number | undefined }[] = [
  { value: "7d", label: "7 días", days: 7 },
  { value: "30d", label: "30 días", days: 30 },
  { value: "90d", label: "90 días", days: 90 },
  { value: "all", label: "Todo", days: undefined },
];

type WebAuthnJson = Record<string, unknown> & {
  challenge?: string | ArrayBuffer;
  user?: Record<string, unknown> & { id?: string | ArrayBuffer };
  allowCredentials?: Array<Record<string, unknown> & { id?: string | ArrayBuffer }>;
  excludeCredentials?: Array<Record<string, unknown> & { id?: string | ArrayBuffer }>;
};

const emptyActivation: ActivationFields = {
  nombre: "",
  apellidos: "",
  correo: "",
  fecha_nacimiento: "",
  sexo: "",
  telefono: "",
};

function decodeBase64Url(value: string): ArrayBuffer {
  const base64 = value.replace(/-/g, "+").replace(/_/g, "/");
  const padded = base64 + "=".repeat((4 - (base64.length % 4)) % 4);
  return Uint8Array.from(atob(padded), (character) => character.charCodeAt(0)).buffer;
}

function preparePublicKey(json: Record<string, unknown>): PublicKeyCredentialRequestOptions | PublicKeyCredentialCreationOptions {
  const options = structuredClone(json) as WebAuthnJson;
  if (typeof options.challenge === "string") options.challenge = decodeBase64Url(options.challenge);
  if (typeof options.user?.id === "string") options.user.id = decodeBase64Url(options.user.id);
  for (const list of [options.allowCredentials, options.excludeCredentials]) {
    for (const credential of list ?? []) {
      if (typeof credential.id === "string") credential.id = decodeBase64Url(credential.id);
    }
  }
  return options as unknown as PublicKeyCredentialRequestOptions | PublicKeyCredentialCreationOptions;
}

function encodeBase64Url(value: BufferSource | null): string | null {
  if (!value) return null;
  const bytes = value instanceof ArrayBuffer
    ? new Uint8Array(value)
    : new Uint8Array(value.buffer, value.byteOffset, value.byteLength);
  let binary = "";
  for (const byte of bytes) binary += String.fromCharCode(byte);
  return btoa(binary).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/g, "");
}

function serializeCredential(credential: PublicKeyCredential): WebAuthnCredentialPayload {
  const rawResponse = credential.response as unknown as Record<string, BufferSource | null>;
  const response: Record<string, string | null> = {};
  for (const key of ["clientDataJSON", "authenticatorData", "signature", "userHandle", "attestationObject"]) {
    if (key in rawResponse) response[key] = encodeBase64Url(rawResponse[key]);
  }
  return {
    id: credential.id,
    rawId: encodeBase64Url(credential.rawId) ?? "",
    type: "public-key",
    response,
  };
}

function messageFor(error: unknown): string {
  return error instanceof ApiClientError || error instanceof Error
    ? error.message
    : "No se pudo completar la solicitud.";
}

function formatDate(value: string, timeZone?: string): string {
  return new Intl.DateTimeFormat("es-MX", { dateStyle: "medium", timeStyle: "short", ...(timeZone ? { timeZone } : {}) }).format(new Date(value));
}

export default function Home() {
  const [signedIn, setSignedIn] = useState(false);
  const [online, setOnline] = useState(true);
  const [activationCode, setActivationCode] = useState<string | null>(null);
  const [activationPurpose, setActivationPurpose] = useState<"ALTA" | "RECUPERACION" | null>(null);
  const [activationFields, setActivationFields] = useState(emptyActivation);
  const [tokenState, setTokenState] = useState<TokenRequestStatus | null>(null);
  const [reading, setReading] = useState({ sistolica: "", diastolica: "", pulso: "", comentarios: "" });
  const [busy, setBusy] = useState(false);
  const [notice, setNotice] = useState<{ title: string; detail: string; tone?: NoticeTone } | null>(null);
  const [view, setView] = useState<PatientView>("registro");
  const [period, setPeriod] = useState<Period>("30d");
  const [history, setHistory] = useState<Reading[]>([]);
  const [chartReadings, setChartReadings] = useState<Reading[]>([]);
  const [profile, setProfile] = useState<PatientProfile | null>(null);
  const [loadingView, setLoadingView] = useState(false);

  const refreshTokenState = useCallback(async () => {
    try {
      const status = await apiRequest<TokenRequestStatus>("/paciente/me/solicitudes-reactivacion-token/actual");
      setTokenState(status);
    } catch (error) {
      setTokenState(null);
      setNotice({ title: "No se pudo consultar el token", detail: messageFor(error), tone: "error" });
    }
  }, []);

  useEffect(() => {
    setSignedIn(Boolean(getAccessToken()));
    const code = new URLSearchParams(window.location.hash.slice(1)).get("activacion");
    setActivationCode(code);
    const syncOnline = () => setOnline(navigator.onLine);
    const expireSession = () => {
      setSignedIn(false);
      setTokenState(null);
    };
    syncOnline();
    window.addEventListener("online", syncOnline);
    window.addEventListener("offline", syncOnline);
    window.addEventListener("presionweb:session-expired", expireSession);
    return () => {
      window.removeEventListener("online", syncOnline);
      window.removeEventListener("offline", syncOnline);
      window.removeEventListener("presionweb:session-expired", expireSession);
    };
  }, []);

  useEffect(() => {
    if (signedIn) void refreshTokenState();
    else setTokenState(null);
  }, [signedIn, refreshTokenState]);

  useEffect(() => {
    if (!signedIn || view === "registro") return;
    let active = true;
    setLoadingView(true);
    const load = async () => {
      try {
        if (view === "historial") {
          const selected = periods.find((item) => item.value === period);
          const query = selected?.days ? `?dias=${selected.days}&limit=200` : "?limit=200";
          const rows = await apiRequest<Reading[]>(`/lecturas/me${query}`);
          if (active) setHistory(rows);
        } else if (view === "graficas") {
          const result = await apiRequest<ChartResponse>(`/lecturas/me/graficas?periodo=${period}`);
          if (active) setChartReadings(result.lecturas);
        } else {
          const result = await apiRequest<PatientProfile>("/auth/me");
          if (active) setProfile(result);
        }
      } catch (error) {
        if (active) setNotice({ title: "No se pudo cargar la pantalla", detail: messageFor(error), tone: "error" });
      } finally {
        if (active) setLoadingView(false);
      }
    };
    void load();
    return () => { active = false; };
  }, [signedIn, view, period]);

  async function signIn(): Promise<void> {
    if (!window.PublicKeyCredential || !navigator.credentials) {
      throw new Error("Este navegador no admite passkeys. Abre PresionWeb en un navegador compatible.");
    }
    const challenge = await apiRequest<WebAuthnOptionsResponse>("/paciente/auth/passkey/opciones", {
      method: "POST",
      body: "{}",
    });
    const credential = await navigator.credentials.get({
      publicKey: preparePublicKey(challenge.publicKey) as PublicKeyCredentialRequestOptions,
    });
    if (!(credential instanceof PublicKeyCredential)) throw new Error("No se completó la autenticación con passkey.");
    const session = await apiRequest<SessionResponse>("/paciente/auth/passkey/verificar", {
      method: "POST",
      body: JSON.stringify({ challenge_id: challenge.challenge_id, credential: serializeCredential(credential) }),
    });
    setAccessToken(session.access_token);
    setSignedIn(true);
    setNotice({ title: "Sesión iniciada", detail: "Ya puedes registrar una lectura.", tone: "success" });
  }

  async function startActivation(event: FormEvent<HTMLFormElement>): Promise<void> {
    event.preventDefault();
    if (!activationCode) return;
    setBusy(true);
    setNotice(null);
    try {
      if (!navigator.credentials || !window.PublicKeyCredential) {
        throw new Error("Este navegador no admite passkeys. Abre PresionWeb en un navegador compatible.");
      }
      const challenge = await apiRequest<WebAuthnOptionsResponse>("/paciente/activaciones-passkey/opciones", {
        method: "POST",
        body: JSON.stringify({ codigo: activationCode }),
      });
      const purpose = challenge.proposito ?? "ALTA";
      setActivationPurpose(purpose);
      if (purpose === "ALTA") {
        const required = ["nombre", "apellidos"] as const;
        for (const key of required) {
          if (!activationFields[key].trim()) throw new Error("Escribe tu nombre y apellidos para completar el alta.");
        }
      }
      const credential = await navigator.credentials.create({
        publicKey: preparePublicKey(challenge.publicKey) as PublicKeyCredentialCreationOptions,
      });
      if (!(credential instanceof PublicKeyCredential)) throw new Error("No se pudo crear la passkey.");

      const payload: Record<string, unknown> = {
        codigo: activationCode,
        challenge_id: challenge.challenge_id,
        credential: serializeCredential(credential),
      };
      if (purpose === "ALTA") {
        for (const key of Object.keys(activationFields) as (keyof ActivationFields)[]) {
          const value = activationFields[key].trim();
          if (value) payload[key] = value;
        }
      }

      const session = await apiRequest<SessionResponse>("/paciente/activaciones-passkey/completar", {
        method: "POST",
        body: JSON.stringify(payload),
      });
      setAccessToken(session.access_token);
      setSignedIn(true);
      setActivationCode(null);
      window.history.replaceState(null, "", window.location.pathname + window.location.search);
      setNotice({ title: "Acceso activado", detail: "Ya puedes registrar tu primera lectura.", tone: "success" });
    } catch (error) {
      setNotice({ title: "No se pudo activar el acceso", detail: messageFor(error), tone: "error" });
    } finally {
      setBusy(false);
    }
  }

  async function signOut(): Promise<void> {
    try {
      await apiRequest<void>("/paciente/auth/passkey/cerrar-sesion", { method: "POST" });
    } catch {
      // El cierre local debe funcionar aunque la API no esté disponible.
    }
    setSignedIn(false);
    setTokenState(null);
    clearSession();
  }

  async function requestReactivation(): Promise<void> {
    setBusy(true);
    try {
      await apiRequest("/paciente/me/solicitudes-reactivacion-token", { method: "POST", body: "{}" });
      await refreshTokenState();
      setNotice({ title: "Solicitud enviada", detail: "El equipo administrativo la revisará." });
    } catch (error) {
      setNotice({ title: "No se pudo enviar la solicitud", detail: messageFor(error), tone: "error" });
    } finally {
      setBusy(false);
    }
  }

  async function submitReading(event: FormEvent<HTMLFormElement>): Promise<void> {
    event.preventDefault();
    const systolic = Number(reading.sistolica);
    const diastolic = Number(reading.diastolica);
    const pulse = Number(reading.pulso);
    if (!Number.isInteger(systolic) || systolic < 80 || systolic > 300 ||
        !Number.isInteger(diastolic) || diastolic < 40 || diastolic > 200 ||
        !Number.isInteger(pulse) || pulse < 30 || pulse > 250 || systolic <= diastolic) {
      setNotice({ title: "Revisa los valores", detail: "Usa sistólica 80–300, diastólica 40–200, pulso 30–250 y una sistólica mayor que la diastólica.", tone: "warning" });
      return;
    }
    setBusy(true);
    try {
      const zone = Intl.DateTimeFormat().resolvedOptions().timeZone || "UTC";
      const payload: ReadingCreate = {
        sistolica: systolic,
        diastolica: diastolic,
        pulso: pulse,
        zona_horaria_registro: zone,
        comentarios: reading.comentarios.trim() || null,
      };
      const saved = await apiRequest<Reading>("/lecturas", { method: "POST", body: JSON.stringify(payload) });
      const tone = saved.estado === "VERDE" ? "success" : saved.estado === "AMARILLO" ? "warning" : saved.estado === "ROJO" ? "error" : undefined;
      setNotice({
        title: `Lectura registrada · ${saved.estado.replaceAll("_", " ")}`,
        detail: `${saved.sistolica}/${saved.diastolica} mmHg · pulso ${saved.pulso} lpm · ${formatDate(saved.fecha_hora, saved.zona_horaria_registro)}`,
        tone,
      });
      setReading({ sistolica: "", diastolica: "", pulso: "", comentarios: "" });
    } catch (error) {
      setNotice({ title: "No se pudo guardar la lectura", detail: messageFor(error), tone: "error" });
    } finally {
      setBusy(false);
    }
  }

  const tokenMessage = tokenState?.solicitud?.estado === "PENDIENTE"
    ? "Solicitud enviada. El equipo administrativo la revisará."
    : tokenState?.estado_token === "ACTIVO" && tokenState.solicitud?.estado === "RESUELTA"
      ? "Token nuevo disponible. Es el mismo token que ya tienes."
      : tokenState?.estado_token === "ACTIVO"
        ? "Tu token está activo."
        : tokenState?.estado_token === "REVOCADO"
          ? "Tu token está revocado."
          : "El token está vencido o aún no se ha generado.";

  return (
    <main className={styles.container}>
      <header className={styles.header}>
        <div className={styles.brandMark} aria-hidden="true">+</div>
        <h1>PresionWeb</h1>
        <p>Registro de presión arterial</p>
      </header>

      {!online && <p className={styles.offline} role="status">Sin conexión. Tus datos no se guardan sin internet.</p>}

      <section className={styles.card} aria-live="polite">
        <p className={styles.sessionText}>{signedIn ? "Sesión iniciada con passkey." : "Inicia sesión con tu passkey para registrar una lectura."}</p>
        {!signedIn ? (
          <button className={styles.primaryButton} type="button" disabled={busy} onClick={() => {
            setBusy(true);
            void signIn().catch((error) => setNotice({ title: "No se pudo iniciar sesión", detail: messageFor(error), tone: "error" })).finally(() => setBusy(false));
          }}>
            {busy ? "Conectando…" : "Ingresar con passkey"}
          </button>
        ) : (
          <button className={styles.secondaryButton} type="button" disabled={busy} onClick={() => void signOut()}>
            Cerrar sesión
          </button>
        )}
      </section>

      {activationCode && !signedIn && (
        <section className={styles.card}>
          <h2>{activationPurpose === "RECUPERACION" ? "Recupera tu acceso" : "Activa tu acceso"}</h2>
          <p>Crea una passkey en este dispositivo. El enlace de activación es de un solo uso y vence en 10 minutos.</p>
          <form className={styles.form} onSubmit={(event) => void startActivation(event)}>
            {activationPurpose !== "RECUPERACION" && (
              <>
                <label className={styles.field}>Nombre
                  <input autoComplete="given-name" value={activationFields.nombre} onChange={(event) => setActivationFields({ ...activationFields, nombre: event.target.value })} maxLength={100} />
                </label>
                <label className={styles.field}>Apellidos
                  <input autoComplete="family-name" value={activationFields.apellidos} onChange={(event) => setActivationFields({ ...activationFields, apellidos: event.target.value })} maxLength={150} />
                </label>
                <label className={styles.field}>Correo (opcional)
                  <input autoComplete="email" type="email" value={activationFields.correo} onChange={(event) => setActivationFields({ ...activationFields, correo: event.target.value })} maxLength={255} />
                </label>
                <label className={styles.field}>Fecha de nacimiento (opcional)
                  <input type="date" value={activationFields.fecha_nacimiento} onChange={(event) => setActivationFields({ ...activationFields, fecha_nacimiento: event.target.value })} />
                </label>
                <label className={styles.field}>Sexo (opcional)
                  <input value={activationFields.sexo} onChange={(event) => setActivationFields({ ...activationFields, sexo: event.target.value })} maxLength={20} />
                </label>
                <label className={styles.field}>Teléfono (opcional)
                  <input autoComplete="tel" value={activationFields.telefono} onChange={(event) => setActivationFields({ ...activationFields, telefono: event.target.value })} maxLength={50} />
                </label>
              </>
            )}
            <button className={styles.primaryButton} type="submit" disabled={busy}>
              {busy ? "Preparando passkey…" : activationPurpose === "RECUPERACION" ? "Crear nueva passkey" : "Crear passkey y activar"}
            </button>
          </form>
        </section>
      )}

      {signedIn && (
        <>
          <nav className={styles.navigation} aria-label="Secciones de la cuenta">
            {([ ["registro", "Registrar"], ["historial", "Historial"], ["graficas", "Gráficas"], ["cuenta", "Mi cuenta"] ] as const).map(([key, label]) => (
              <button key={key} type="button" className={`${styles.navButton} ${view === key ? styles.navSelected : ""}`} aria-current={view === key ? "page" : undefined} onClick={() => setView(key)}>{label}</button>
            ))}
          </nav>

          {view === "registro" && <>
          <section className={styles.card}>
            <div className={styles.sectionHeading}>
              <div><span className={styles.eyebrow}>NUEVA MEDICIÓN</span><h2>Registra tu lectura</h2></div>
              <span className={styles.clock} aria-hidden="true">◷</span>
            </div>
            <form className={styles.form} onSubmit={(event) => void submitReading(event)}>
              <label className={styles.field}>Presión sistólica <span>(mmHg)</span>
                <input inputMode="numeric" type="number" min={80} max={300} step={1} placeholder="120" required value={reading.sistolica} onChange={(event) => setReading({ ...reading, sistolica: event.target.value })} />
              </label>
              <label className={styles.field}>Presión diastólica <span>(mmHg)</span>
                <input inputMode="numeric" type="number" min={40} max={200} step={1} placeholder="80" required value={reading.diastolica} onChange={(event) => setReading({ ...reading, diastolica: event.target.value })} />
              </label>
              <label className={styles.field}>Pulso <span>(latidos por minuto)</span>
                <input inputMode="numeric" type="number" min={30} max={250} step={1} placeholder="72" required value={reading.pulso} onChange={(event) => setReading({ ...reading, pulso: event.target.value })} />
              </label>
              <label className={styles.field}>Notas <span>(opcional)</span>
                <input type="text" maxLength={500} placeholder="Por ejemplo, después de descansar" value={reading.comentarios} onChange={(event) => setReading({ ...reading, comentarios: event.target.value })} />
              </label>
              <button className={styles.primaryButton} type="submit" disabled={busy || !online}>
                {busy ? "Guardando…" : "Guardar lectura"}
              </button>
              <p className={styles.helper}>La fecha y hora se asignan al guardar.</p>
            </form>
          </section>

          <section className={styles.card} aria-live="polite">
            <div className={styles.sectionHeading}><div><span className={styles.eyebrow}>MÉDICO PRINCIPAL</span><h2>Estado de tu token</h2></div></div>
            <p className={styles.tokenText}>{tokenState ? tokenMessage : "Consultando estado…"}</p>
            {tokenState?.estado_token === "REVOCADO" && tokenState.solicitud?.estado !== "PENDIENTE" && (
              <button className={styles.secondaryButton} type="button" disabled={busy} onClick={() => void requestReactivation()}>
                Solicitar reactivación
              </button>
            )}
          </section>
          </>}

          {view === "historial" && <section className={styles.card}>
            <div className={styles.sectionHeading}><div><span className={styles.eyebrow}>TUS MEDICIONES</span><h2>Historial</h2></div></div>
            <div className={styles.periods} aria-label="Filtrar historial">
              {periods.map((item) => <button key={item.value} type="button" className={`${styles.periodButton} ${period === item.value ? styles.periodSelected : ""}`} aria-pressed={period === item.value} onClick={() => setPeriod(item.value)}>{item.label}</button>)}
            </div>
            {loadingView ? <p role="status">Cargando historial…</p> : history.length === 0 ? <p>Aún no hay lecturas en este período.</p> : <ol className={styles.readingList}>
              {history.map((item) => <li key={item.id} className={styles.readingItem}>
                <div className={styles.readingTop}><time dateTime={item.fecha_hora}>{formatDate(item.fecha_hora, item.zona_horaria_registro)}</time><span className={`${styles.stateBadge} ${styles[`state${item.estado}`]}`}>{item.estado.replaceAll("_", " ")}</span></div>
                <p><strong>{item.sistolica}/{item.diastolica}</strong> mmHg <span>·</span> Pulso <strong>{item.pulso}</strong> lpm</p>
                {item.comentarios && <p className={styles.readingComment}>{item.comentarios}</p>}
              </li>)}
            </ol>}
            <p className={styles.helper}>Las lecturas guardadas no se pueden editar ni eliminar.</p>
          </section>}

          {view === "graficas" && <section className={styles.card}>
            <div className={styles.sectionHeading}><div><span className={styles.eyebrow}>EVOLUCIÓN</span><h2>Gráficas</h2></div></div>
            <div className={styles.periods} aria-label="Período de gráficas">
              {periods.map((item) => <button key={item.value} type="button" className={`${styles.periodButton} ${period === item.value ? styles.periodSelected : ""}`} aria-pressed={period === item.value} onClick={() => setPeriod(item.value)}>{item.label}</button>)}
            </div>
            {loadingView ? <p role="status">Cargando gráficas…</p> : chartReadings.length === 0 ? <p>Aún no hay lecturas en este período para graficar.</p> : <>
              <ReadingChart title="Presión arterial" readings={chartReadings} keys={["sistolica", "diastolica"]} labels={["Sistólica", "Diastólica"]} colors={["#0f4c81", "#42a58a"]} />
              <ReadingChart title="Pulso" readings={chartReadings} keys={["pulso"]} labels={["Pulso"]} colors={["#b56c20"]} />
              <p className={styles.helper}>Cada punto corresponde a una lectura registrada.</p>
            </>}
          </section>}

          {view === "cuenta" && <>
            <section className={styles.card}>
              <div className={styles.sectionHeading}><div><span className={styles.eyebrow}>PERFIL</span><h2>Mi cuenta</h2></div></div>
              {loadingView && !profile ? <p role="status">Cargando datos…</p> : profile ? <dl className={styles.profileList}>
                <div><dt>Nombre</dt><dd>{profile.nombre_completo}</dd></div>
                <div><dt>Acceso</dt><dd>Passkey</dd></div>
                <div><dt>Identificador de paciente</dt><dd>{profile.paciente_id ?? "—"}</dd></div>
              </dl> : <p>No se pudieron obtener los datos de la cuenta.</p>}
            </section>
            <section className={styles.card} aria-live="polite">
              <div className={styles.sectionHeading}><div><span className={styles.eyebrow}>MÉDICO PRINCIPAL</span><h2>Estado de tu token</h2></div></div>
              <p className={styles.tokenText}>{tokenState ? tokenMessage : "Consultando estado…"}</p>
              {tokenState?.vence_en && <p className={styles.helper}>Vigencia hasta {formatDate(tokenState.vence_en)}.</p>}
              {tokenState?.estado_token === "REVOCADO" && tokenState.solicitud?.estado !== "PENDIENTE" && <button className={styles.secondaryButton} type="button" disabled={busy} onClick={() => void requestReactivation()}>Solicitar reactivación</button>}
            </section>
            <section className={styles.card}><button className={styles.secondaryButton} type="button" disabled={busy} onClick={() => void signOut()}>Cerrar sesión</button></section>
          </>}
        </>
      )}

      {notice && (
        <section className={`${styles.notice} ${notice.tone ? styles[notice.tone] : ""}`} role="status" aria-live="polite">
          <h2>{notice.title}</h2><p>{notice.detail}</p>
          <button className={styles.dismissButton} type="button" onClick={() => setNotice(null)} aria-label="Cerrar mensaje">Cerrar</button>
        </section>
      )}
      <footer className={styles.footer}>PresionWeb es una herramienta de seguimiento para compartir tus mediciones con tu médico.</footer>
    </main>
  );
}

function ReadingChart({ title, readings, keys, labels, colors }: {
  title: string;
  readings: Reading[];
  keys: ("sistolica" | "diastolica" | "pulso")[];
  labels: string[];
  colors: string[];
}) {
  const width = 640;
  const height = 210;
  const padX = 34;
  const padY = 24;
  const values = readings.flatMap((item) => keys.map((key) => item[key]));
  const min = Math.min(...values);
  const max = Math.max(...values);
  const span = Math.max(max - min, 1);
  const point = (value: number, index: number) => {
    const x = readings.length <= 1 ? width / 2 : padX + (index * (width - padX * 2)) / (readings.length - 1);
    const y = height - padY - ((value - min) * (height - padY * 2)) / span;
    return `${x},${y}`;
  };
  return <section className={styles.chartSection} aria-label={title}>
    <h3>{title}</h3>
    <div className={styles.chartFrame}>
      <svg viewBox={`0 0 ${width} ${height}`} role="img" aria-label={`${title}, ${readings.length} lecturas`}>
        {[0, 0.5, 1].map((fraction) => {
          const y = padY + fraction * (height - padY * 2);
          const value = Math.round(max - fraction * span);
          return <g key={fraction}><line x1={padX} x2={width - padX} y1={y} y2={y} stroke="#e4ebf1" strokeWidth="1" /><text x="2" y={y + 4} fill="#687b8e" fontSize="12">{value}</text></g>;
        })}
        {keys.map((key, series) => <g key={key}>
          {readings.length > 1 && <polyline points={readings.map((item, index) => point(item[key], index)).join(" ")} fill="none" stroke={colors[series]} strokeWidth="3" strokeLinejoin="round" strokeLinecap="round" />}
          {readings.map((item, index) => <circle key={item.id} cx={point(item[key], index).split(",")[0]} cy={point(item[key], index).split(",")[1]} r="4" fill={colors[series]}><title>{`${formatDate(item.fecha_hora, item.zona_horaria_registro)}: ${labels[series]} ${item[key]}`}</title></circle>)}
        </g>)}
      </svg>
    </div>
    <ul className={styles.chartLegend}>{labels.map((label, index) => <li key={label}><span style={{ backgroundColor: colors[index] }} />{label}</li>)}</ul>
    <p className={styles.chartRange}>{formatDate(readings[0].fecha_hora, readings[0].zona_horaria_registro)} <span>—</span> {formatDate(readings[readings.length - 1].fecha_hora, readings[readings.length - 1].zona_horaria_registro)}</p>
  </section>;
}
