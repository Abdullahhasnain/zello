export type CheckoutCommand =
  | { kind: "field"; field: "customerName" | "customerPhone" | "deliveryAddress" | "deliveryCity"; value: string }
  | { kind: "review" }
  | { kind: "confirm" };

export function parseCheckoutCommand(message: string): CheckoutCommand | null {
  const text = message.trim();
  if (/^(?:confirm (?:my )?order|order confirm karo|آرڈر کی تصدیق کرو)$/i.test(text)) return { kind: "confirm" };
  if (/^(?:place (?:my )?order|submit (?:my )?order|order place karo|آرڈر کرو)$/i.test(text)) return { kind: "review" };
  const match = text.match(/^(?:my\s+|میرا\s+)?(name|phone(?: number)?|city|address|naam|number|shehar|pata|نام|فون|شہر|پتہ)\s+(?:is|hai|he|ہے)?\s*[:–-]?\s*(.+)$/i);
  if (!match?.[2]) return null;
  const field = ({name:"customerName",naam:"customerName",نام:"customerName",phone:"customerPhone","phone number":"customerPhone",number:"customerPhone",فون:"customerPhone",city:"deliveryCity",shehar:"deliveryCity",شہر:"deliveryCity",address:"deliveryAddress",pata:"deliveryAddress",پتہ:"deliveryAddress"} as const)[match[1].toLowerCase() as "name"];
  const value = match[2].trim();
  return field && value ? { kind: "field", field, value } : null;
}
