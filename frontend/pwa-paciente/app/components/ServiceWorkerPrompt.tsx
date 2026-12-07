import { useRegisterSW } from "virtual:pwa-register/react";
import styles from "./ServiceWorkerPrompt.module.css";

export function ServiceWorkerPrompt() {
  const { offlineReady, needRefresh, updateServiceWorker } = useRegisterSW({ immediate: true });
  const [isOfflineReady, setOfflineReady] = offlineReady;
  const [needsRefresh, setNeedsRefresh] = needRefresh;

  if (!isOfflineReady && !needsRefresh) return null;

  const close = () => {
    setOfflineReady(false);
    setNeedsRefresh(false);
  };

  return (
    <aside className={styles.notice} aria-live="polite">
      <p>{needsRefresh ? "Hay una actualización disponible." : "La interfaz está lista para abrirse sin conexión."}</p>
      {needsRefresh && (
        <button className={styles.button} type="button" onClick={() => updateServiceWorker(true)}>
          Actualizar
        </button>
      )}
      <button className={styles.button} type="button" onClick={close}>
        Cerrar
      </button>
    </aside>
  );
}
