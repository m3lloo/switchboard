import type { Tweak, TweaksResponse } from "./types";

// Flask injects a random token into index.html. In dev the placeholder stays,
// so we fall back to the fixed token used by `python app.py --dev`.
const meta = document.querySelector('meta[name="sb-token"]')?.getAttribute("content");
const TOKEN = meta && meta !== "__SB_TOKEN__" ? meta : "dev-token";

async function request<T>(path: string, init: RequestInit = {}): Promise<T> {
  const res = await fetch(path, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      "X-Switchboard-Token": TOKEN,
    },
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.error ?? `Request failed (${res.status})`);
  return data as T;
}

export const getTweaks = () => request<TweaksResponse>("/api/tweaks");

export const setTweak = (id: string, enabled: boolean) =>
  request<{ tweak: Tweak }>(`/api/tweaks/${id}`, {
    method: "POST",
    body: JSON.stringify({ enabled }),
  });

export const createRestorePoint = () =>
  request<{ message: string }>("/api/restore-point", { method: "POST" });
