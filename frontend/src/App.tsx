import { useCallback, useEffect, useMemo, useState } from "react";
import { createRestorePoint, getTweaks, setTweak } from "./api";
import type { Tweak } from "./types";

const ALL = "All";

export default function App() {
  const [tweaks, setTweaks] = useState<Tweak[]>([]);
  const [isAdmin, setIsAdmin] = useState(true);
  const [demo, setDemo] = useState(false);
  const [loading, setLoading] = useState(true);
  const [category, setCategory] = useState(ALL);
  const [busy, setBusy] = useState<Set<string>>(new Set());
  const [restoring, setRestoring] = useState(false);
  const [notice, setNotice] = useState<{ text: string; error: boolean } | null>(null);

  const say = useCallback((text: string, error = false) => setNotice({ text, error }), []);

  useEffect(() => {
    getTweaks()
      .then((r) => {
        setTweaks(r.tweaks);
        setIsAdmin(r.is_admin);
        setDemo(r.demo);
      })
      .catch((e: Error) => say(`Can't reach the Switchboard server. ${e.message}`, true))
      .finally(() => setLoading(false));
  }, [say]);

  useEffect(() => {
    if (!notice) return;
    const t = setTimeout(() => setNotice(null), 5000);
    return () => clearTimeout(t);
  }, [notice]);

  const categories = useMemo(() => [ALL, ...Array.from(new Set(tweaks.map((t) => t.category)))], [tweaks]);
  const visible = tweaks.filter((t) => category === ALL || t.category === category);
  const appliedCount = tweaks.filter((t) => t.enabled).length;

  async function toggle(tweak: Tweak) {
    const next = !tweak.enabled;
    setBusy((b) => new Set(b).add(tweak.id));
    try {
      const { tweak: updated } = await setTweak(tweak.id, next);
      setTweaks((list) => list.map((t) => (t.id === updated.id ? updated : t)));
      say(`${next ? "Applied" : "Reverted"}: ${tweak.name}.`);
    } catch (e) {
      say((e as Error).message, true);
    } finally {
      setBusy((b) => {
        const copy = new Set(b);
        copy.delete(tweak.id);
        return copy;
      });
    }
  }

  async function restorePoint() {
    setRestoring(true);
    try {
      say((await createRestorePoint()).message);
    } catch (e) {
      say((e as Error).message, true);
    } finally {
      setRestoring(false);
    }
  }

  return (
    <div className="shell">
      <header className="top">
        <div>
          <h1>Switchboard</h1>
          <p className="sub">
            {loading ? "Loading tweaks…" : `${appliedCount} of ${tweaks.length} tweaks applied`}
          </p>
        </div>
        <button className="btn" onClick={restorePoint} disabled={restoring}>
          {restoring ? "Creating…" : "Create restore point"}
        </button>
      </header>

      {demo && (
        <p className="banner">Demo mode: you're not on Windows, so nothing on your system changes.</p>
      )}
      {!demo && !isAdmin && (
        <p className="banner warn">
          Switchboard isn't running as administrator. Tweaks that need it will fail.
        </p>
      )}

      <div className="layout">
        <nav className="cats" aria-label="Categories">
          {categories.map((c) => (
            <button
              key={c}
              className={c === category ? "cat active" : "cat"}
              onClick={() => setCategory(c)}
            >
              {c}
              <span>{c === ALL ? tweaks.length : tweaks.filter((t) => t.category === c).length}</span>
            </button>
          ))}
        </nav>

        <main className="board">
          {!loading && visible.length === 0 && <p className="empty">No tweaks in this category.</p>}
          {visible.map((t) => (
            <div className="row" key={t.id}>
              <span className={t.enabled ? "lamp on" : "lamp"} aria-hidden="true" />
              <div className="info">
                <h2>{t.name}</h2>
                <p>{t.description}</p>
                <div className="tags">
                  <span className="tag">{t.category}</span>
                  {t.risk === "medium" && <span className="tag amber">Review before applying</span>}
                  {t.needs_admin && <span className="tag">Needs administrator</span>}
                </div>
              </div>
              <button
                role="switch"
                aria-checked={t.enabled}
                aria-label={t.name}
                className={t.enabled ? "switch on" : "switch"}
                disabled={busy.has(t.id)}
                onClick={() => toggle(t)}
              >
                <span className="knob" />
              </button>
              <span className="state">{t.enabled ? "Applied" : "Not applied"}</span>
            </div>
          ))}
        </main>
      </div>

      {notice && (
        <div className={notice.error ? "toast error" : "toast"} role="status">
          {notice.text}
        </div>
      )}
    </div>
  );
}
