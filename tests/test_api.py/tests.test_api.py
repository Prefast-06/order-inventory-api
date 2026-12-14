from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_order_rollback_on_insufficient_stock():
    # Kullanıcı ve ürün oluştur
    u = client.post("/users", json={"email": "test@example.com", "full_name": "Berke Test"}).json()
    p = client.post("/products", json={"sku": "LAPTOP-01", "name": "Dev Laptop", "price": 1000.0, "stock": 2}).json()

    # Stoktan fazla (5 adet) sipariş dene -> 400 dönmeli ve stok 2 kalmalı
    res = client.post("/orders", json={
        "user_id": u["id"],
        "items": [{"product_id": p["id"], "quantity": 5}]
    })
    assert res.status_code == 400

    # Stoğun değişmediğini doğrula
    products = client.get("/products").json()
    target = next(item for item in products if item["id"] == p["id"])
    assert target["stock"] == 2