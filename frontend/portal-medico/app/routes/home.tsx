import { useCallback, useEffect, useState, type FormEvent, type ReactNode } from "react";
import { apiRequest, clearSession, configureApiClient, getAccessToken, setAccessToken } from "@presionweb/api-client";
import type { Reading, ReadingState, SessionResponse } from "@presionweb/api-client";
import type { MetaFunction } from "react-router";
import styles from "./home.module.css";

configureApiClient(import.meta.env.VITE_API_BASE_URL);
export const meta: MetaFunction = () => [{ title: "Portales — PresionWeb" }];

type View = "dashboard" | "pacientes" | "alertas" | "detalle" | "historial" | "graficas" | "umbrales" | "perfil" | "password";
type Period = "7d" | "30d" | "90d" | "all";
type Filter = "TODOS" | ReadingState | "RECIENTES";
interface DoctorProfile { usuario_id: number; medico_id?: number | null; rol: "MEDICO" | "ADMIN"; nombre_completo: string }
interface PatientSummary { paciente_id: number; nombre_completo: string; ultima_lectura: Reading; estado: ReadingState; sin_lecturas_recientes: boolean }
interface PatientDetail { paciente_id: number; nombre_completo: string; ultima_lectura: Reading; estado: ReadingState }
interface Dashboard { total_pacientes: number; verdes: number; amarillos: number; rojos: number; sin_clasificar: number; pacientes_prioritarios: PatientSummary[] }
interface DoctorGraph { periodo: Period; umbrales: Thresholds | null; lecturas: Reading[] }
interface Thresholds { sistolica_amarilla: number; sistolica_roja: number; diastolica_amarilla: number; diastolica_roja: number; sistolica_aislada_roja_desde: number; pulso_rojo_menor_que: number }
interface ThresholdResponse { paciente_id: number; configurada: boolean; umbrales: Thresholds | null }
interface AlertRow { paciente_id: number; nombre_completo: string; ultima_lectura: Reading; estado: ReadingState }
interface TokenRequest { id: number; paciente_id: number; nombre_completo: string | null; solicitada_en: string; estado: "PENDIENTE" | "RESUELTA"; estado_token: "ACTIVO" | "REVOCADO" | "VENCIDO"; vence_en: string | null }
const periods: { value: Period; label: string; days?: number }[] = [{ value: "7d", label: "7 días", days: 7 }, { value: "30d", label: "30 días", days: 30 }, { value: "90d", label: "90 días", days: 90 }, { value: "all", label: "Todo" }];
const emptyThresholdInputs: Record<keyof Thresholds, string> = { sistolica_amarilla: "", sistolica_roja: "", diastolica_amarilla: "", diastolica_roja: "", sistolica_aislada_roja_desde: "", pulso_rojo_menor_que: "" };

function errorMessage(error: unknown) { return error instanceof Error ? error.message : "No se pudo completar la solicitud."; }
function dateTime(value: string, zone?: string) { return value ? new Intl.DateTimeFormat("es-MX", { dateStyle: "medium", timeStyle: "short", ...(zone ? { timeZone: zone } : {}) }).format(new Date(value)) : "—"; }
function stateLabel(state: ReadingState) { return state.replaceAll("_", " "); }

export default function Home() {
  const [token, setToken] = useState(() => Boolean(getAccessToken()));
  const [profile, setProfile] = useState<DoctorProfile | null>(null);
  const [view, setView] = useState<View>("dashboard");
  const [busy, setBusy] = useState(false);
  const [notice, setNotice] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [dashboard, setDashboard] = useState<Dashboard | null>(null);
  const [patients, setPatients] = useState<PatientSummary[]>([]);
  const [alerts, setAlerts] = useState<AlertRow[]>([]);
  const [query, setQuery] = useState("");
  const [filter, setFilter] = useState<Filter>("TODOS");
  const [gravity, setGravity] = useState("TODAS");
  const [selectedId, setSelectedId] = useState<number | null>(null);
  const [patientDetail, setPatientDetail] = useState<PatientDetail | null>(null);
  const [history, setHistory] = useState<Reading[]>([]);
  const [period, setPeriod] = useState<Period>("30d");
  const [graph, setGraph] = useState<DoctorGraph | null>(null);
  const [thresholdResponse, setThresholdResponse] = useState<ThresholdResponse | null>(null);
  const [thresholds, setThresholds] = useState<Record<keyof Thresholds, string>>(emptyThresholdInputs);
  const [passwordFields, setPasswordFields] = useState({ actual: "", nueva: "", confirmar: "" });
  const [adminRequests, setAdminRequests] = useState<TokenRequest[]>([]);
  const [adminFilter, setAdminFilter] = useState<"pendiente" | "todas">("pendiente");
  const [adminSelected, setAdminSelected] = useState<TokenRequest | null>(null);
  const [adminReauthPassword, setAdminReauthPassword] = useState("");

  const logout = useCallback(() => { clearSession(); setToken(false); setProfile(null); setView("dashboard"); setNotice(""); }, []);
  const loadProfile = useCallback(async () => {
    const result = await apiRequest<DoctorProfile>("/auth/me");
    if (result.rol !== "MEDICO" && result.rol !== "ADMIN") { logout(); throw new Error("Esta cuenta no tiene acceso a estos portales."); }
    setProfile(result);
    return result;
  }, [logout]);
  const loadAdminRequests = useCallback(async () => {
    const rows = await apiRequest<TokenRequest[]>(`/admin/solicitudes-token?estado=${adminFilter}&limit=200`);
    setAdminRequests(rows);
  }, [adminFilter]);
  const loadDashboard = useCallback(async () => setDashboard(await apiRequest<Dashboard>("/medico/dashboard")), []);
  const loadPatients = useCallback(async () => {
    const params = new URLSearchParams();
    if (query.trim()) params.set("busqueda", query.trim());
    if (["VERDE", "AMARILLO", "ROJO", "SIN_CLASIFICAR"].includes(filter)) params.set("estado", filter);
    const qs = params.toString();
    const rows = await apiRequest<PatientSummary[]>(`/medico/pacientes${qs ? `?${qs}` : ""}`);
    setPatients(filter === "RECIENTES" ? rows.filter((row) => row.sin_lecturas_recientes) : rows);
  }, [query, filter]);
  const loadAlerts = useCallback(async () => setAlerts(await apiRequest<AlertRow[]>(`/medico/alertas?gravedad=${gravity}`)), [gravity]);
  const loadDetail = useCallback(async () => {
    if (selectedId == null) return;
    const detail = await apiRequest<PatientDetail>(`/medico/pacientes/${selectedId}`);
    setPatientDetail(detail);
  }, [selectedId]);
  const loadHistory = useCallback(async () => {
    if (selectedId == null) return;
    const selected = periods.find((item) => item.value === period);
    const query = selected?.days ? `?dias=${selected.days}&limit=500` : "?limit=500";
    setHistory(await apiRequest<Reading[]>(`/medico/pacientes/${selectedId}/lecturas${query}`));
  }, [selectedId, period]);
  const loadGraph = useCallback(async () => {
    if (selectedId == null) return;
    setGraph(await apiRequest<DoctorGraph>(`/medico/pacientes/${selectedId}/graficas?periodo=${period}`));
  }, [selectedId, period]);
  const loadThresholds = useCallback(async () => {
    if (selectedId == null) return;
    const result = await apiRequest<ThresholdResponse>(`/medico/pacientes/${selectedId}/umbrales`);
    setThresholdResponse(result);
    setThresholds(result.umbrales ? Object.fromEntries(Object.entries(result.umbrales).map(([key, value]) => [key, String(value)])) as Record<keyof Thresholds, string> : { ...emptyThresholdInputs });
  }, [selectedId]);

  useEffect(() => {
    if (!token) return;
    let active = true;
    void loadProfile().then((user) => { if (active && user.rol === "MEDICO") return loadDashboard(); }).catch((error) => { if (active) setNotice(errorMessage(error)); });
    return () => { active = false; };
  }, [token, loadProfile, loadDashboard]);
  useEffect(() => {
    if (!token || profile?.rol !== "MEDICO") return;
    let active = true;
    const load = async () => {
      try {
        if (view === "dashboard") await loadDashboard();
        if (view === "pacientes") await loadPatients();
        if (view === "alertas") await loadAlerts();
        if (view === "detalle") await loadDetail();
        if (view === "historial") await loadHistory();
        if (view === "graficas") await loadGraph();
        if (view === "umbrales") await loadThresholds();
      } catch (error) { if (active) setNotice(errorMessage(error)); }
    };
    void load();
    return () => { active = false; };
  }, [token, profile, view, loadDashboard, loadPatients, loadAlerts, loadDetail, loadHistory, loadGraph, loadThresholds]);
  useEffect(() => {
    if (!token || profile?.rol !== "ADMIN") return;
    void loadAdminRequests().catch((error) => setNotice(errorMessage(error)));
  }, [token, profile, loadAdminRequests]);
  useEffect(() => {
    const expire = () => { setToken(false); setProfile(null); };
    window.addEventListener("presionweb:session-expired", expire);
    return () => window.removeEventListener("presionweb:session-expired", expire);
  }, []);

  async function login(event: FormEvent<HTMLFormElement>) {
    event.preventDefault(); setBusy(true); setNotice("");
    try {
      const session = await apiRequest<SessionResponse>("/auth/login", { method: "POST", body: JSON.stringify({ email, password }) });
      if (session.rol !== "MEDICO" && session.rol !== "ADMIN") throw new Error("Esta cuenta no tiene acceso a estos portales.");
      setAccessToken(session.access_token); setToken(true); setPassword("");
    } catch (error) { setNotice(errorMessage(error)); }
    finally { setBusy(false); }
  }
  function openPatient(id: number, target: View = "detalle") { setSelectedId(id); setView(target); setNotice(""); }
  async function saveThresholds(event: FormEvent<HTMLFormElement>) {
    event.preventDefault(); if (selectedId == null) return; setBusy(true); setNotice("");
    try {
      const payload = Object.fromEntries(Object.entries(thresholds).map(([key, value]) => [key, Number(value)])) as unknown as Thresholds;
      const result = await apiRequest<ThresholdResponse>(`/medico/pacientes/${selectedId}/umbrales`, { method: "PUT", body: JSON.stringify(payload) });
      setThresholdResponse(result); setNotice("Umbrales guardados.");
    } catch (error) { setNotice(errorMessage(error)); }
    finally { setBusy(false); }
  }
  async function changePassword(event: FormEvent<HTMLFormElement>) {
    event.preventDefault(); if (passwordFields.nueva !== passwordFields.confirmar) { setNotice("La nueva contraseña y su confirmación no coinciden."); return; }
    setBusy(true); setNotice("");
    try {
      await apiRequest("/auth/change-password", { method: "POST", body: JSON.stringify({ password_actual: passwordFields.actual, password_nueva: passwordFields.nueva, password_confirmacion: passwordFields.confirmar }) });
      setPasswordFields({ actual: "", nueva: "", confirmar: "" }); setView("perfil"); setNotice("Contraseña actualizada.");
    } catch (error) { setNotice(errorMessage(error)); }
    finally { setBusy(false); }
  }
  async function reactivateAdminToken(event: FormEvent<HTMLFormElement>) {
    event.preventDefault(); if (!adminSelected) return;
    const sessionToken = getAccessToken();
    if (!sessionToken) { logout(); return; }
    setBusy(true); setNotice("");
    try {
      const step = await apiRequest<SessionResponse>("/auth/step-up", { method: "POST", body: JSON.stringify({ password_actual: adminReauthPassword }) });
      if (step.rol !== "ADMIN") throw new Error("La reautenticación no corresponde a una cuenta administrativa.");
      setAccessToken(step.access_token);
      const result = await apiRequest<{ vence_en: string }>(`/admin/solicitudes-token/${adminSelected.id}/reactivar`, { method: "POST" });
      setNotice(`Solicitud atendida. El token existente quedó activo hasta ${dateTime(result.vence_en)}.`);
      setAdminSelected(null); setAdminReauthPassword("");
      await loadAdminRequests();
    } catch (error) { setNotice(errorMessage(error)); }
    finally { if (getAccessToken()) setAccessToken(sessionToken); setBusy(false); }
  }

  if (!token) return <main className={styles.loginPage}>
    <section className={styles.loginCard}>
      <div className={styles.brand}><span className={styles.mark}>+</span><div><p className={styles.eyebrow}>PRESIONWEB</p><h1>Acceso al portal</h1></div></div>
      <p className={styles.muted}>Inicia sesión con tu cuenta médica o administrativa.</p>
      <form className={styles.form} onSubmit={(event) => void login(event)}>
        <label>Correo electrónico<input type="email" autoComplete="username" required value={email} onChange={(event) => setEmail(event.target.value)} /></label>
        <label>Contraseña<input type="password" autoComplete="current-password" required value={password} onChange={(event) => setPassword(event.target.value)} /></label>
        <button className={styles.primary} disabled={busy}>{busy ? "Ingresando…" : "Iniciar sesión"}</button>
      </form>
      {notice && <p className={styles.error} role="alert">{notice}</p>}
    </section>
  </main>;

  if (profile?.rol === "ADMIN") return <div className={`${styles.shell} ${styles.adminShell}`}>
    <aside className={styles.sidebar}>
      <div className={styles.brand}><span className={styles.mark}>+</span><div><p className={styles.eyebrow}>PRESIONWEB</p><strong>Administración</strong></div></div>
      <nav aria-label="Navegación principal"><button className={styles.navActive}><span>◷</span> Solicitudes de token</button></nav>
      <div className={styles.sidebarBottom}><div className={styles.adminIdentity}><span>{profile.nombre_completo.slice(0, 1)}</span><div><strong>{profile.nombre_completo}</strong><small>Administrador</small></div></div><button onClick={logout}>Cerrar sesión</button><small>Gestión con datos mínimos</small></div>
    </aside>
    <main className={styles.main}>
      <header className={styles.topbar}><div><p className={styles.eyebrow}>PORTAL ADMINISTRATIVO</p><h1>Solicitudes de token</h1><p>Revisa solicitudes y reactiva el token asignado, sin mostrar su secreto.</p></div><div className={styles.adminHeaderMark}>✓</div></header>
      {notice && <div className={styles.notice} role="status"><span>{notice}</span><button onClick={() => setNotice("")} aria-label="Cerrar aviso">×</button></div>}
      <section className={styles.panel}>
        <div className={styles.panelHead}><div><h2>Reactivación solicitada</h2><p>Al reactivarlo, el token actual inicia una nueva vigencia de 12 meses.</p></div><label>Mostrar<select value={adminFilter} onChange={(event) => setAdminFilter(event.target.value as "pendiente" | "todas")}><option value="pendiente">Pendientes</option><option value="todas">Todas</option></select></label></div>
        {adminRequests.length ? <div className={styles.tableWrap}><table><thead><tr><th>Paciente</th><th>Solicitud</th><th>Estado token</th><th>Vigente hasta</th><th>Estado solicitud</th><th /></tr></thead><tbody>{adminRequests.map((row) => <tr key={row.id}><td><strong>{row.nombre_completo ?? "Paciente"}</strong><small>ID paciente {row.paciente_id} · solicitud #{row.id}</small></td><td>{dateTime(row.solicitada_en)}</td><td><span className={`${styles.adminStatus} ${styles[`token${row.estado_token}`]}`}>{row.estado_token}</span></td><td>{dateTime(row.vence_en ?? "")}</td><td><span className={`${styles.adminStatus} ${row.estado === "PENDIENTE" ? styles.pending : styles.resolved}`}>{row.estado === "PENDIENTE" ? "Pendiente" : "Resuelta"}</span></td><td>{row.estado === "PENDIENTE" && <button className={styles.primarySmall} onClick={() => { setAdminSelected(row); setAdminReauthPassword(""); setNotice(""); }}>Reactivar token</button>}</td></tr>)}</tbody></table></div> : <div className={styles.empty}><span>✓</span><strong>{adminFilter === "pendiente" ? "No hay solicitudes pendientes" : "No hay solicitudes"}</strong><p>Las solicitudes de pacientes aparecerán aquí.</p></div>}
        <p className={styles.caption}>La pantalla muestra únicamente identidad mínima, fechas y estados. Nunca presenta el secreto del token.</p>
      </section>
    </main>
    {adminSelected && <div className={styles.adminScrim} role="presentation" onMouseDown={(event) => { if (event.target === event.currentTarget && !busy) setAdminSelected(null); }}>
      <section className={styles.adminDialog} role="dialog" aria-modal="true" aria-labelledby="reactivate-title"><button className={styles.adminClose} type="button" disabled={busy} onClick={() => setAdminSelected(null)} aria-label="Cerrar">×</button>
        <div className={styles.adminDialogIcon}>↻</div><p className={styles.eyebrow}>CONFIRMACIÓN ADMINISTRATIVA</p><h2 id="reactivate-title">Reactivar el token existente</h2><p>Se renovará por 12 meses para <strong>{adminSelected.nombre_completo ?? `paciente ${adminSelected.paciente_id}`}</strong>. No se generará ni mostrará un token nuevo.</p>
        <form className={styles.form} onSubmit={(event) => void reactivateAdminToken(event)}><label>Confirma tu contraseña de administrador<input type="password" autoComplete="current-password" required value={adminReauthPassword} onChange={(event) => setAdminReauthPassword(event.target.value)} /></label><p className={styles.adminHelper}>Esta confirmación habilita la acción por un período breve.</p><div className={styles.actions}><button className={styles.primary} disabled={busy}>{busy ? "Revalidando y reactivando…" : "Confirmar reactivación"}</button><button className={styles.secondary} type="button" disabled={busy} onClick={() => setAdminSelected(null)}>Cancelar</button></div></form>
      </section>
    </div>}
  </div>;

  if (!profile) return <main className={styles.loginPage}><section className={styles.loginCard}>Cargando sesión…</section></main>;

  const activeTitle: Record<View, string> = { dashboard: "Dashboard", pacientes: "Pacientes", alertas: "Alertas", detalle: "Detalle del paciente", historial: "Historial", graficas: "Gráficas", umbrales: "Configuración de umbrales", perfil: "Mi perfil", password: "Cambio de contraseña" };
  return <div className={styles.shell}>
    <aside className={styles.sidebar}>
      <div className={styles.brand}><span className={styles.mark}>+</span><div><p className={styles.eyebrow}>PRESIONWEB</p><strong>Portal médico</strong></div></div>
      <nav aria-label="Navegación principal" className={styles.nav}>
        {([["dashboard", "▦", "Dashboard"], ["pacientes", "♧", "Pacientes"], ["alertas", "◉", "Alertas"]] as [View, string, string][]).map(([key, icon, label]) => <button key={key} className={view === key ? styles.navActive : ""} onClick={() => { setView(key); setNotice(""); }}><span aria-hidden="true">{icon}</span>{label}</button>)}
      </nav>
      <div className={styles.sidebarBottom}>
        <button onClick={() => { setView("perfil"); setNotice(""); }}>Mi perfil</button>
        <button onClick={logout}>Cerrar sesión</button>
        <small>PresionWeb · seguimiento médico</small>
      </div>
    </aside>
    <main className={styles.main}>
      <header className={styles.topbar}><div><p className={styles.eyebrow}>SEGUIMIENTO MULTIPACIENTE</p><h1>{activeTitle[view]}</h1></div><div className={styles.userChip}><span>{profile?.nombre_completo?.slice(0, 1) ?? "M"}</span><div><strong>{profile?.nombre_completo ?? "Médico"}</strong><small>Cuenta médica</small></div></div></header>
      {notice && <div className={styles.notice} role="status"><span>{notice}</span><button onClick={() => setNotice("")} aria-label="Cerrar aviso">×</button></div>}

      {view === "dashboard" && <>
        <div className={styles.welcome}><div><h2>Resumen de pacientes</h2><p>Estado de las últimas lecturas registradas.</p></div><button className={styles.primarySmall} onClick={() => setView("pacientes")}>Ver pacientes</button></div>
        <div className={styles.stats}>
          <Stat label="Pacientes totales" value={dashboard?.total_pacientes ?? "—"} tone="blue" />
          <Stat label="Verdes" value={dashboard?.verdes ?? "—"} tone="green" />
          <Stat label="Amarillos" value={dashboard?.amarillos ?? "—"} tone="yellow" />
          <Stat label="Rojos" value={dashboard?.rojos ?? "—"} tone="red" />
          <Stat label="Sin clasificar" value={dashboard?.sin_clasificar ?? "—"} tone="gray" />
        </div>
        <section className={styles.panel}><div className={styles.panelHead}><div><h2>Pacientes con alertas</h2><p>Ordenados por prioridad devuelta por el sistema.</p></div><button className={styles.textButton} onClick={() => setView("alertas")}>Ver todas →</button></div>
          {dashboard?.pacientes_prioritarios.length ? <PatientTable rows={dashboard.pacientes_prioritarios} onOpen={(id) => openPatient(id)} /> : <Empty title="No hay alertas para mostrar" text="Las lecturas nuevas aparecerán aquí cuando el backend las clasifique en amarillo o rojo." />}
        </section>
      </>}

      {view === "pacientes" && <section className={styles.panel}>
        <div className={styles.panelHead}><div><h2>Pacientes activos</h2><p>Consulta las cifras de pacientes dados de alta.</p></div><span className={styles.countPill}>{patients.length} resultados</span></div>
        <div className={styles.filters}><label className={styles.search}>Buscar paciente<input value={query} onChange={(event) => setQuery(event.target.value)} placeholder="Nombre del paciente" /></label><label>Estado<select value={filter} onChange={(event) => setFilter(event.target.value as Filter)}><option value="TODOS">Todos</option><option value="VERDE">Verdes</option><option value="AMARILLO">Amarillos</option><option value="ROJO">Rojos</option><option value="SIN_CLASIFICAR">Sin clasificar</option><option value="RECIENTES">Sin lecturas en 72 horas</option></select></label></div>
        <PatientTable rows={patients} onOpen={(id) => openPatient(id)} />
      </section>}

      {view === "alertas" && <section className={styles.panel}>
        <div className={styles.panelHead}><div><h2>Centro de alertas</h2><p>Prioridad visual dentro del portal.</p></div><label>Gravedad<select value={gravity} onChange={(event) => setGravity(event.target.value)}><option value="TODAS">Todas</option><option value="ROJA">Solo rojas</option><option value="AMARILLA">Solo amarillas</option></select></label></div>
        <PatientTable rows={alerts.map((row) => ({ ...row, sin_lecturas_recientes: false }))} onOpen={(id) => openPatient(id)} />
        <p className={styles.caption}>No se envían mensajes ni notificaciones externas.</p>
      </section>}

      {view === "detalle" && <>
        <Back onClick={() => setView("pacientes")} />
        {patientDetail && <section className={styles.panel}>
          <div className={styles.patientHero}><div><p className={styles.eyebrow}>PACIENTE · {patientDetail.paciente_id}</p><h2>{patientDetail.nombre_completo}</h2><p>Última lectura · {dateTime(patientDetail.ultima_lectura.fecha_hora, patientDetail.ultima_lectura.zona_horaria_registro)}</p></div><Badge state={patientDetail.estado} /></div>
          <div className={styles.readingSummary}><Metric label="Presión arterial" value={`${patientDetail.ultima_lectura.sistolica}/${patientDetail.ultima_lectura.diastolica}`} unit="mmHg" /><Metric label="Pulso" value={patientDetail.ultima_lectura.pulso} unit="lpm" /><Metric label="Estado" value={stateLabel(patientDetail.estado)} unit="" /></div>
          <div className={styles.actions}><button className={styles.primarySmall} onClick={() => setView("historial")}>Ver historial</button><button className={styles.secondary} onClick={() => setView("graficas")}>Ver gráficas</button><button className={styles.secondary} onClick={() => setView("umbrales")}>Configurar umbrales</button></div>
          <p className={styles.caption}>La ficha muestra únicamente el nombre y las cifras disponibles para consulta.</p>
        </section>}
      </>}

      {view === "historial" && <section className={styles.panel}>
        <div className={styles.panelHead}><div><h2>{patientDetail?.nombre_completo ?? "Historial de lecturas"}</h2><p>Lecturas en orden cronológico inverso. Solo consulta.</p></div><PeriodSelect period={period} setPeriod={setPeriod} /></div>
        {history.length ? <div className={styles.tableWrap}><table><thead><tr><th>Fecha y hora</th><th>Sistólica</th><th>Diastólica</th><th>Pulso</th><th>Estado</th></tr></thead><tbody>{history.map((row) => <tr key={row.id}><td>{dateTime(row.fecha_hora, row.zona_horaria_registro)}</td><td>{row.sistolica} mmHg</td><td>{row.diastolica} mmHg</td><td>{row.pulso} lpm</td><td><Badge state={row.estado} /></td></tr>)}</tbody></table></div> : <Empty title="Sin lecturas en este período" text="Prueba con un período más amplio." />}
        <Back onClick={() => setView("detalle")} label="Volver al detalle" />
      </section>}

      {view === "graficas" && <section className={styles.panel}>
        <div className={styles.panelHead}><div><h2>{patientDetail?.nombre_completo ?? "Evolución de lecturas"}</h2><p>Series recibidas del backend.</p></div><PeriodSelect period={period} setPeriod={setPeriod} /></div>
        {graph?.lecturas.length ? <><DataChart title="Presión sistólica" readings={graph.lecturas} keyName="sistolica" color="#1765a0" references={graph.umbrales ? [{ value: graph.umbrales.sistolica_amarilla, label: "Amarillo", color: "#cf9816" }, { value: graph.umbrales.sistolica_roja, label: "Rojo", color: "#c74a46" }, { value: graph.umbrales.sistolica_aislada_roja_desde, label: "Rojo aislado", color: "#a73838" }] : []} /><DataChart title="Presión diastólica" readings={graph.lecturas} keyName="diastolica" color="#27866b" references={graph.umbrales ? [{ value: graph.umbrales.diastolica_amarilla, label: "Amarillo", color: "#cf9816" }, { value: graph.umbrales.diastolica_roja, label: "Rojo", color: "#c74a46" }] : []} /><DataChart title="Pulso" readings={graph.lecturas} keyName="pulso" color="#9561a8" references={graph.umbrales ? [{ value: graph.umbrales.pulso_rojo_menor_que, label: "Umbral bajo", color: "#c74a46" }] : []} /></> : <Empty title="Sin lecturas para graficar" text="No hay datos disponibles en este período." />}
        <Back onClick={() => setView("detalle")} label="Volver al detalle" />
      </section>}

      {view === "umbrales" && <section className={styles.panel}>
        <div className={styles.panelHead}><div><p className={styles.eyebrow}>CONFIGURACIÓN COMPARTIDA</p><h2>{patientDetail?.nombre_completo ?? "Umbrales del paciente"}</h2><p>Solo el médico principal vigente puede guardar cambios. El servidor valida el permiso.</p></div>{thresholdResponse && <span className={thresholdResponse.configurada ? styles.countPill : styles.warningPill}>{thresholdResponse.configurada ? "Configurada" : "Sin configurar"}</span>}</div>
        {thresholdResponse && !thresholdResponse.configurada && <p className={styles.inlineInfo}>No hay configuración registrada. Los campos quedan vacíos hasta que captures valores aprobados.</p>}
        <form className={styles.thresholdForm} onSubmit={(event) => void saveThresholds(event)}>
          {([["sistolica_amarilla", "Sistólica · inicio amarillo", 80, 300], ["sistolica_roja", "Sistólica · inicio rojo", 80, 300], ["diastolica_amarilla", "Diastólica · inicio amarillo", 40, 200], ["diastolica_roja", "Diastólica · inicio rojo", 40, 200], ["sistolica_aislada_roja_desde", "Sistólica aislada · inicio rojo", 141, 300], ["pulso_rojo_menor_que", "Pulso · rojo por debajo de", 25, 150]] as [keyof Thresholds, string, number, number][]).map(([key, label, min, max]) => <label key={key}>{label}<input type="number" min={min} max={max} required value={thresholds[key]} onChange={(event) => setThresholds({ ...thresholds, [key]: event.target.value })} /></label>)}
          <div className={styles.actions}><button className={styles.primarySmall} disabled={busy}>Guardar configuración</button><button type="button" className={styles.secondary} onClick={() => setView("detalle")}>Volver al detalle</button></div>
        </form>
        <p className={styles.caption}>Los estados de las lecturas se conservan tal como los calculó el backend al registrarlas.</p>
      </section>}

      {view === "perfil" && <section className={styles.panel}>
        <div className={styles.panelHead}><div><p className={styles.eyebrow}>CUENTA MÉDICA</p><h2>{profile?.nombre_completo ?? "Mi perfil"}</h2><p>Datos que entrega el perfil disponible para esta sesión.</p></div></div>
        <dl className={styles.profile}><div><dt>Rol</dt><dd>Médico</dd></div><div><dt>Identificador médico</dt><dd>{profile?.medico_id ?? "—"}</dd></div><div><dt>Pacientes consultables</dt><dd>{dashboard?.total_pacientes ?? "—"}</dd></div></dl>
        <div className={styles.actions}><button className={styles.primarySmall} onClick={() => setView("password")}>Cambiar contraseña</button><button className={styles.secondary} onClick={logout}>Cerrar sesión</button></div>
        <p className={styles.caption}>El endpoint de perfil actual no entrega especialidad ni correo; no se muestran datos de ejemplo.</p>
      </section>}

      {view === "password" && <section className={`${styles.panel} ${styles.narrow}`}><div className={styles.panelHead}><div><h2>Cambio de contraseña</h2><p>Usa al menos 8 caracteres.</p></div></div>
        <form className={styles.form} onSubmit={(event) => void changePassword(event)}>
          <label>Contraseña actual<input type="password" autoComplete="current-password" required value={passwordFields.actual} onChange={(event) => setPasswordFields({ ...passwordFields, actual: event.target.value })} /></label>
          <label>Nueva contraseña<input type="password" autoComplete="new-password" minLength={8} required value={passwordFields.nueva} onChange={(event) => setPasswordFields({ ...passwordFields, nueva: event.target.value })} /></label>
          <label>Confirmar nueva contraseña<input type="password" autoComplete="new-password" minLength={8} required value={passwordFields.confirmar} onChange={(event) => setPasswordFields({ ...passwordFields, confirmar: event.target.value })} /></label>
          <div className={styles.actions}><button className={styles.primarySmall} disabled={busy}>Guardar</button><button type="button" className={styles.secondary} onClick={() => setView("perfil")}>Cancelar</button></div>
        </form>
      </section>}
    </main>
  </div>;
}

function Stat({ label, value, tone }: { label: string; value: ReactNode; tone: string }) { return <article className={`${styles.stat} ${styles[`tone${tone}`]}`}><span>{label}</span><strong>{value}</strong></article>; }
function Badge({ state }: { state: ReadingState }) { return <span className={`${styles.badge} ${styles[`state${state}`]}`}>{stateLabel(state)}</span>; }
function PatientTable({ rows, onOpen }: { rows: PatientSummary[]; onOpen: (id: number) => void }) { return rows.length ? <div className={styles.tableWrap}><table><thead><tr><th>Paciente</th><th>Última lectura</th><th>Pulso</th><th>Estado</th><th>Actualización</th><th /></tr></thead><tbody>{rows.map((row) => <tr key={row.paciente_id}><td><button className={styles.patientLink} onClick={() => onOpen(row.paciente_id)}>{row.nombre_completo}</button><small>ID {row.paciente_id}</small></td><td><strong>{row.ultima_lectura.sistolica}/{row.ultima_lectura.diastolica}</strong> mmHg</td><td>{row.ultima_lectura.pulso} lpm</td><td><Badge state={row.estado} /></td><td>{row.sin_lecturas_recientes ? <span className={styles.warningPill}>Más de 72 h</span> : dateTime(row.ultima_lectura.fecha_hora, row.ultima_lectura.zona_horaria_registro)}</td><td><button className={styles.textButton} onClick={() => onOpen(row.paciente_id)}>Ver →</button></td></tr>)}</tbody></table></div> : <Empty title="No hay pacientes para este filtro" text="Prueba otra búsqueda o estado." />; }
function Empty({ title, text }: { title: string; text: string }) { return <div className={styles.empty}><span aria-hidden="true">⌕</span><strong>{title}</strong><p>{text}</p></div>; }
function Metric({ label, value, unit }: { label: string; value: ReactNode; unit: string }) { return <div><span>{label}</span><strong>{value}</strong><small>{unit}</small></div>; }
function Back({ onClick, label = "Volver a pacientes" }: { onClick: () => void; label?: string }) { return <button className={styles.back} onClick={onClick}>← {label}</button>; }
function PeriodSelect({ period, setPeriod }: { period: Period; setPeriod: (period: Period) => void }) { return <div className={styles.periods} aria-label="Período">{periods.map((item) => <button key={item.value} aria-pressed={period === item.value} className={period === item.value ? styles.periodActive : ""} onClick={() => setPeriod(item.value)}>{item.label}</button>)}</div>; }

function DataChart({ title, readings, keyName, color, references }: { title: string; readings: Reading[]; keyName: "sistolica" | "diastolica" | "pulso"; color: string; references: { value: number; label: string; color: string }[] }) {
  const w = 720, h = 190, left = 48, right = 15, top = 18, bottom = 26;
  const values = readings.map((row) => row[keyName]);
  const domainValues = [...values, ...references.map((item) => item.value)];
  const min = Math.min(...domainValues), max = Math.max(...domainValues), span = Math.max(max - min, 1);
  const x = (index: number) => readings.length < 2 ? w / 2 : left + index * (w - left - right) / (readings.length - 1);
  const y = (value: number) => h - bottom - ((value - min) / span) * (h - top - bottom);
  return <section className={styles.chart}><div className={styles.chartTitle}><h3>{title}</h3><span>{readings.length} lecturas</span></div><div className={styles.chartFrame}><svg viewBox={`0 0 ${w} ${h}`} role="img" aria-label={`${title}, ${readings.length} lecturas`}>
    {[0, 0.5, 1].map((f) => <g key={f}><line x1={left} x2={w - right} y1={top + f * (h - top - bottom)} y2={top + f * (h - top - bottom)} stroke="#e7edf2" /><text x="2" y={top + f * (h - top - bottom) + 4} fontSize="11" fill="#65798b">{Math.round(max - f * span)}</text></g>)}
    {references.map((ref) => <g key={ref.label}><line x1={left} x2={w - right} y1={y(ref.value)} y2={y(ref.value)} stroke={ref.color} strokeDasharray="6 5" /><text x={w - right - 90} y={y(ref.value) - 5} fontSize="11" fill={ref.color}>{ref.label} {ref.value}</text></g>)}
    {readings.length > 1 && <polyline points={readings.map((r, i) => `${x(i)},${y(r[keyName])}`).join(" ")} fill="none" stroke={color} strokeWidth="3" strokeLinejoin="round" strokeLinecap="round" />}
    {readings.map((r, i) => <circle key={r.id} cx={x(i)} cy={y(r[keyName])} r="3.5" fill={color}><title>{`${dateTime(r.fecha_hora, r.zona_horaria_registro)}: ${r[keyName]}`}</title></circle>)}
  </svg></div><div className={styles.chartFoot}><span><i style={{ background: color }} />Lectura</span>{references.map((ref) => <span key={ref.label}><i style={{ background: ref.color }} />{ref.label} · {ref.value}</span>)}</div></section>;
}
