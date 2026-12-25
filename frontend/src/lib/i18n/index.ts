import { en, type Messages } from "./en";

type Join<K, P> = K extends string ? (P extends string ? `${K}.${P}` : never) : never;
type Leaves<T> = T extends string
  ? never
  : { [K in keyof T]: T[K] extends string ? K : Join<K, Leaves<T[K]>> }[keyof T];

export type MessageKey = Leaves<Messages>;

const catalogue: Messages = en;

/**
 * Look up a UI string by dotted key and fill `{name}` placeholders.
 * `t("auth.login.title")`, `t("dues.balance", { amount: "Rs 1,200" })`.
 */
export function t(key: MessageKey, params?: Record<string, string | number>): string {
  let value: unknown = catalogue;
  for (const part of key.split(".")) {
    value = (value as Record<string, unknown>)[part];
  }
  let text = typeof value === "string" ? value : key;
  if (params) {
    for (const [name, replacement] of Object.entries(params)) {
      text = text.replaceAll(`{${name}}`, String(replacement));
    }
  }
  return text;
}
