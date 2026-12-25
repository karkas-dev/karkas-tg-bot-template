"""Unit tests for ShopDB persistence layer."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src.db import ShopDB


def test_catalog_cart_order_flow(tmp_path: Path) -> None:
    db = ShopDB(tmp_path / "test.db")
    products = db.list_products()
    assert len(products) >= 4

    db.add_to_cart(42, products[0]["id"])
    db.add_to_cart(42, products[0]["id"])
    cart = db.get_cart(42)
    assert cart[0]["qty"] == 2
    assert cart[0]["subtotal"] == products[0]["price"] * 2

    order = db.create_order(42, "@client")
    assert order["total"] == products[0]["price"] * 2
    assert db.get_cart(42) == []
    assert len(db.recent_orders()) == 1

    lead_id = db.save_lead(42, "Алексей", "Нужен бот", "@alex")
    assert lead_id == 1
    db.close()
