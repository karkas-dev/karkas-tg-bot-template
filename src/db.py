"""SQLite storage layer for Karkas Telegram Shop & Lead Bot."""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any

DEFAULT_PRODUCTS = [
    ("Лендинг под запуск", "Дизайн, вёрстка, анимации, SEO и заявки в Telegram", 30000),
    ("Telegram-магазин", "Каталог, корзина, статусы, оплата и админ-уведомления", 35000),
    ("AI-ассистент (RAG)", "Ответы по базе знаний компании 24/7 + веб-виджет", 40000),
    ("CRM / Личный кабинет", "Канбан, роли, фильтры, отчёты и интеграции по API", 65000),
]


class ShopDB:
    def __init__(self, path: str | Path = "shop.db") -> None:
        self.conn = sqlite3.connect(str(path))
        self.conn.row_factory = sqlite3.Row
        self._init_schema()

    def _init_schema(self) -> None:
        cur = self.conn.cursor()
        cur.executescript(
            """
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT NOT NULL,
                price INTEGER NOT NULL
            );
            CREATE TABLE IF NOT EXISTS cart (
                user_id INTEGER NOT NULL,
                product_id INTEGER NOT NULL,
                qty INTEGER NOT NULL DEFAULT 1,
                PRIMARY KEY (user_id, product_id),
                FOREIGN KEY (product_id) REFERENCES products(id)
            );
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                contact TEXT NOT NULL,
                total INTEGER NOT NULL,
                items_text TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'new',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS leads (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                name TEXT NOT NULL,
                task TEXT NOT NULL,
                contact TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            );
            """
        )
        count = cur.execute("SELECT COUNT(*) FROM products").fetchone()[0]
        if count == 0:
            cur.executemany(
                "INSERT INTO products (title, description, price) VALUES (?, ?, ?)",
                DEFAULT_PRODUCTS,
            )
        self.conn.commit()

    def list_products(self) -> list[dict[str, Any]]:
        rows = self.conn.execute("SELECT * FROM products ORDER BY id").fetchall()
        return [dict(r) for r in rows]

    def get_product(self, product_id: int) -> dict[str, Any] | None:
        row = self.conn.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
        return dict(row) if row else None

    def add_to_cart(self, user_id: int, product_id: int) -> None:
        self.conn.execute(
            """
            INSERT INTO cart (user_id, product_id, qty) VALUES (?, ?, 1)
            ON CONFLICT(user_id, product_id) DO UPDATE SET qty = qty + 1
            """,
            (user_id, product_id),
        )
        self.conn.commit()

    def clear_cart(self, user_id: int) -> None:
        self.conn.execute("DELETE FROM cart WHERE user_id = ?", (user_id,))
        self.conn.commit()

    def get_cart(self, user_id: int) -> list[dict[str, Any]]:
        rows = self.conn.execute(
            """
            SELECT p.id, p.title, p.price, c.qty, (p.price * c.qty) AS subtotal
            FROM cart c JOIN products p ON p.id = c.product_id
            WHERE c.user_id = ? ORDER BY p.id
            """,
            (user_id,),
        ).fetchall()
        return [dict(r) for r in rows]

    def create_order(self, user_id: int, contact: str) -> dict[str, Any]:
        items = self.get_cart(user_id)
        if not items:
            raise ValueError("Cart is empty")
        total = sum(i["subtotal"] for i in items)
        items_text = "; ".join(f"{i['title']} ×{i['qty']} ({i['subtotal']} ₽)" for i in items)
        cur = self.conn.execute(
            "INSERT INTO orders (user_id, contact, total, items_text) VALUES (?, ?, ?, ?)",
            (user_id, contact, total, items_text),
        )
        self.clear_cart(user_id)
        self.conn.commit()
        return {"id": cur.lastrowid, "total": total, "items_text": items_text, "contact": contact}

    def save_lead(self, user_id: int, name: str, task: str, contact: str) -> int:
        cur = self.conn.execute(
            "INSERT INTO leads (user_id, name, task, contact) VALUES (?, ?, ?, ?)",
            (user_id, name, task, contact),
        )
        self.conn.commit()
        return int(cur.lastrowid)

    def close(self) -> None:
        self.conn.close()

    def recent_orders(self, limit: int = 10) -> list[dict[str, Any]]:
        rows = self.conn.execute(
            "SELECT * FROM orders ORDER BY id DESC LIMIT ?",
            (limit,),
        ).fetchall()
        return [dict(r) for r in rows]
