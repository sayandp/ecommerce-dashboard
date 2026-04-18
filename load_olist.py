import pandas as pd
import sqlite3

conn = sqlite3.connect("olist.db")

orders = pd.read_csv("D:/datasets/new pro/data sets/olist_orders_dataset.csv")
order_items = pd.read_csv("D:/datasets/new pro/data sets/olist_order_items_dataset.csv")
payments = pd.read_csv("D:/datasets/new pro/data sets/olist_order_payments_dataset.csv")
customers = pd.read_csv("D:/datasets/new pro/data sets/olist_customers_dataset.csv")
products = pd.read_csv("D:/datasets/new pro/data sets/olist_products_dataset.csv")

orders.to_sql("orders", conn, if_exists="replace", index=False)
order_items.to_sql("order_items", conn, if_exists="replace", index=False)
payments.to_sql("payments", conn, if_exists="replace", index=False)
customers.to_sql("customers", conn, if_exists="replace", index=False)
products.to_sql("products", conn, if_exists="replace", index=False)

conn.close()

print("Loaded successfully")