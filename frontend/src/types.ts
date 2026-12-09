export type Risk = "low" | "medium";

export interface Tweak {
  id: string;
  name: string;
  description: string;
  category: string;
  risk: Risk;
  needs_admin: boolean;
  enabled: boolean; // true = optimization applied
}

export interface TweaksResponse {
  tweaks: Tweak[];
  is_admin: boolean;
  demo: boolean;
}
