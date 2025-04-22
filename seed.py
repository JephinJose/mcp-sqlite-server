import sqlite3
import random
from pathlib import Path

DB = "sample.db"
random.seed(42)

if Path(DB).exists():
    Path(DB).unlink()

con = sqlite3.connect(DB)
cur = con.cursor()

cur.executescript("""
CREATE TABLE customers (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    email TEXT,
    country TEXT,
    signup_date TEXT
);

CREATE TABLE products (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    category TEXT,
    price REAL
);

CREATE TABLE orders (
    id INTEGER PRIMARY KEY,
    customer_id INTEGER REFERENCES customers(id),
    product_id INTEGER REFERENCES products(id),
    quantity INTEGER,
    order_date TEXT
);
""")

countries = ["US", "UK", "DE", "IN", "JP", "BR", "CA", "AU"]
for i in range(1, 51):
    cur.execute(
        "INSERT INTO customers VALUES (?, ?, ?, ?, ?)",
        (i, f"Customer {i}", f"user{i}@example.com", random.choice(countries), f"2024-{random.randint(1,12):02d}-{random.randint(1,28):02d}"),
    )

products = [
    ("Wireless Mouse", "Electronics", 29.99),
    ("Mechanical Keyboard", "Electronics", 119.00),
    ("Standing Desk", "Furniture", 349.00),
    ("Coffee Beans 1kg", "Grocery", 18.50),
    ("Notebook A5", "Stationery", 7.25),
    ("USB-C Hub", "Electronics", 45.00),
    ("Office Chair", "Furniture", 219.00),
    ("Green Tea Pack", "Grocery", 12.00),
]
for i, (n, c, p) in enumerate(products, start=1):
    cur.execute("INSERT INTO products VALUES (?, ?, ?, ?)", (i, n, c, p))

for i in range(1, 201):
    cur.execute(
        "INSERT INTO orders VALUES (?, ?, ?, ?, ?)",
        (i, random.randint(1, 50), random.randint(1, len(products)), random.randint(1, 4),
         f"2025-{random.randint(1,5):02d}-{random.randint(1,28):02d}"),
    )

con.commit()
con.close()
print(f"seeded {DB} with 50 customers, {len(products)} products, 200 orders")
