"""One-shot local demo journey. Creates a pending DEMO COD order with fake details."""
import asyncio

import httpx


BASE = "http://127.0.0.1:8000/api/v1"
SLUG = "zello-voice-demo"


async def main() -> None:
    async with httpx.AsyncClient(base_url=BASE, timeout=120) as client:
        session = await client.post("/auth/guest-session", json={"tenantSlug": SLUG})
        session.raise_for_status()
        token = session.json()["accessToken"]
        client.headers["Authorization"] = f"Bearer {token}"

        catalog = await client.get("/catalog/storefront/products")
        catalog.raise_for_status()
        products = catalog.json()
        assert {p["title"] for p in products} >= {
            "DEMO Blue Kurta", "DEMO White Shirt", "DEMO Black Jacket"
        }
        print(f"Catalog: {len(products)} real demo products", flush=True)

        start = await client.post("/conversations?language=roman_urdu")
        start.raise_for_status()
        conversation_id = start.json()["conversation"]["id"]
        search = await client.post(f"/conversations/{conversation_id}/messages", json={
            "content": "DEMO Blue Kurta ki price kya hai?"
        })
        search.raise_for_status()
        print("Search reply:", search.json()["assistantMessage"]["content"][:180], flush=True)

        add = await client.post(f"/conversations/{conversation_id}/messages", json={
            "content": "DEMO Blue Kurta cart mein daal do"
        })
        add.raise_for_status()
        result = add.json()
        assert result["action"]["type"] == "ADD_TO_CART", result
        cart_id = result["assistantMessage"]["intent"]["cart_id"]
        cart = await client.get(f"/orders/carts/{cart_id}")
        cart.raise_for_status()
        assert len(cart.json()["items"]) == 1
        assert cart.json()["items"][0]["productTitle"] == "DEMO Blue Kurta"
        print("Cart addition confirmed by backend", flush=True)

        item = cart.json()["items"][0]
        quantity = await client.patch(f"/orders/carts/{cart_id}/items/{item['id']}", json={"quantity": 2})
        quantity.raise_for_status()
        assert quantity.json()["items"][0]["quantity"] == 2
        print("Cart quantity update confirmed by backend", flush=True)

        order = await client.post("/orders/checkout", json={
            "cartId": cart_id, "paymentMethod": "cod", "customerName": "Demo Tester",
            "customerPhone": "03000000000", "deliveryAddress": "Demo test address only",
            "deliveryCity": "Lahore", "orderNotes": "DEMO ONLY — do not fulfill",
        })
        order.raise_for_status()
        assert order.json()["status"] == "pending"
        assert float(order.json()["totalAmount"]) == 5000
        print("Demo COD order confirmed:", order.json()["id"], flush=True)


if __name__ == "__main__":
    asyncio.run(main())
