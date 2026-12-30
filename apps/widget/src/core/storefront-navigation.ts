/** Only navigate within the configured storefront after an explicit request. */
export function storefrontNavigationTarget(message: string): "cart" | "checkout" | "home" | null {
  const text = message.trim().toLocaleLowerCase();
  if (/\b(checkout|check out)\b|چیک\s*آؤٹ/.test(text) &&
      /\b(open|show|go|take|proceed|chalo|dikhao|kholo|jana|karna)\b|کھولو|دکھاؤ|چلو/.test(text)) return "checkout";
  if (/\b(cart|basket|bag)\b|کارٹ/.test(text) &&
      /\b(show|open|view|go|take|dikhao|kholo|dekhao)\b|کھولو|دکھاؤ/.test(text)) return "cart";
  if (/\b(continue shopping|back to store|store home|home page)\b|خریداری جاری/.test(text)) return "home";
  return null;
}
