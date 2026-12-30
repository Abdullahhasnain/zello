export type CartEditCommand = { kind: "remove" | "set_quantity"; productName: string; quantity?: number };

/** Require an explicit item name. Ambiguous requests cannot change a cart. */
export function parseCartEditCommand(message: string): CartEditCommand | null {
  const text = message.trim();
  const remove = text.match(/^(?:remove|delete|hatao|nikalo|نکالو|ہٹاؤ)\s+(.+?)(?:\s+(?:from|se|سے)\s+(?:my\s+)?(?:cart|basket|bag|کارٹ))?$/i);
  if (remove?.[1]) return { kind: "remove", productName: remove[1].trim() };
  const quantity = text.match(/^(?:set|change|update|karo|کر دو)\s+(.+?)\s+(?:quantity|qty|count|تعداد)\s+(?:to|at|پر|)?\s*(\d{1,2})$/i);
  if (quantity?.[1] && quantity[2]) {
    const count = Number(quantity[2]);
    if (count >= 1 && count <= 20) return { kind: "set_quantity", productName: quantity[1].trim(), quantity: count };
  }
  return null;
}
