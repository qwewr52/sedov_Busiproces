import sqlite3

DB_NAME = 'inventory.db'

def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

# ВОТ ЭТА ФУНКЦИЯ У ВАС СЕЙЧАС ОТСУТСТВУЕТ ИЛИ НЕ СОХРАНЕНА
def init_db():
    with get_connection() as conn:
        conn.execute('''
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT,
                price REAL,
                stock INTEGER,
                expiry INTEGER,
                status TEXT DEFAULT 'active'
            )
        ''')
        conn.commit()

def get_active_products():
    with get_connection() as conn:
        return conn.execute("SELECT * FROM products WHERE status='active'").fetchall()

def add_product(name, price, stock, expiry):
    with get_connection() as conn:
        # Проверяем, нет ли уже такого товара, чтобы не дублировать при парсинге
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM products WHERE name = ?", (name,))
        exists = cursor.fetchone()
        
        if exists:
            conn.execute("""
                UPDATE products SET price=?, stock=?, expiry=?, status='active' 
                WHERE id=?
            """, (price, stock, expiry, exists['id']))
        else:
            conn.execute("""
                INSERT INTO products (name, price, stock, expiry, status) 
                VALUES (?, ?, ?, ?, 'active')
            """, (name, price, stock, expiry))
        conn.commit()

def delete_product(p_id):
    with get_connection() as conn:
        conn.execute("UPDATE products SET status='hidden' WHERE id=?", (p_id,))
        conn.commit()

def update_product_field(p_id, field, value):
    with get_connection() as conn:
        conn.execute(f"UPDATE products SET {field} = ? WHERE id = ?", (value, p_id))
        conn.commit()

def get_problematic_products():
    with get_connection() as conn:
        return conn.execute("""
            SELECT * FROM products 
            WHERE (price < 10 OR stock < 10 OR expiry <= 1) 
            AND status = 'active'
        """).fetchall()

def process_purchase(cart_ids):
    with get_connection() as conn:
        for p_id in cart_ids:
            conn.execute("UPDATE products SET stock = stock - 1 WHERE id = ? AND stock > 0", (p_id,))
        conn.commit()