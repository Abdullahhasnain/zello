"""Ollama may select an answer, never supply a fact or transaction receipt."""

from app.domain.entities.product import Product, ProductStatus
from app.modules.conversations.reply_composer import format_price


def catalog_choices(language: str, products: list[Product], exact: bool, comparison: bool) -> list[str]:
    index = {"roman_urdu": 1, "urdu": 2}.get(language, 0)

    def say(en: str, roman: str, ur: str) -> str:
        return (en, roman, ur)[index]

    if not products:
        return [
            say("I couldn't find a match. Try a different name?",
                "Koi match nahi mila. Doosra naam bata dein?",
                "کوئی چیز نہیں ملی۔ کوئی اور نام بتائیں؟"),
            say("What are you looking for today?", "Aap kya dhoond rahe hain?", "آپ کیا ڈھونڈ رہے ہیں؟"),
        ]

    prefix = "" if exact else say("Another option: ", "Doosra option: ", "ایک اور آپشن: ")
    prices = [f"{p.title} — {format_price(p.price, p.currency)}" for p in products]
    choices = [prefix + " · ".join(prices[:2])]
    if comparison:
        return choices
    for p, price in zip(products, prices, strict=True):
        amount = format_price(p.price, p.currency)
        choices.append(prefix + say(f"{p.title} costs {amount}.", f"{p.title} ki qeemat {amount} hai.",
                                    f"{p.title} کی قیمت {amount} ہے۔"))
        stock = max(0, p.stock_qty) if p.status == ProductStatus.ACTIVE else 0
        choices.append(prefix + price + say(f". In stock: {stock}.", f". Stock mein {stock} hain.",
                                            f"۔ دستیاب تعداد: {stock}۔"))
        if stock:
            choices.append(prefix + price + say(". Would you like me to add it to your cart?",
                                                ". Cart mein daal doon?", "۔ کارٹ میں ڈال دوں؟"))
        for key, value in list(p.attributes.items())[:6]:
            if isinstance(value, (str, int, float)) and len(str(value)) <= 80:
                choices.append(f"{prefix}{p.title} — {key}: {value}")
    choices.append(say("I can't verify that detail. Which product should I check?",
                       "Yeh detail confirm nahi hai. Kaunsa product check karun?",
                       "اس کی تصدیق نہیں ہو سکی۔ کون سی چیز دیکھوں؟"))
    return choices


def offline_reply(language: str, reason: str) -> str:
    if language == "urdu":
        return "اس وقت اے آئی سے جواب نہیں ملا۔ تھوڑی دیر بعد دوبارہ کوشش کریں۔"
    if language == "roman_urdu":
        return "Abhi AI se jawab nahi mila. Thori dair baad dobara try karein."
    return {
        "timeout": "The assistant took too long. Please try again shortly.",
        "model_missing": "The assistant model isn't ready yet. Please try again later.",
    }.get(reason, "I can't reach the assistant right now. Please try again shortly.")
