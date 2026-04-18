import pandas as pd
import sqlite3
import matplotlib.pyplot as plt

conn = sqlite3.connect("olist.db")

query = """
SELECT strftime('%Y-%m', o.order_purchase_timestamp) AS month,
       SUM(p.payment_value) AS revenue
FROM orders o
JOIN payments p ON o.order_id = p.order_id
GROUP BY month
ORDER BY month;
"""

df = pd.read_sql(query, conn)

plt.figure()
plt.plot(df['month'], df['revenue'])
plt.xticks(rotation=45)
plt.title("Monthly Revenue")
plt.show()