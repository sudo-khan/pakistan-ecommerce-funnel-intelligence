import pandas as pd
import numpy as np
from datetime import datetime, timedelta

np.random.seed(92)

# --- 1. Dimension: Acquisition Channels & CAC (in PKR) ---
channels = [
    {"channel_id": 1, "channel_name": "Meta Ads (Instagram/Facebook)", "avg_cac_pkr": 850.00},
    {"channel_id": 2, "channel_name": "TikTok Shop & Creator Ads", "avg_cac_pkr": 620.00},
    {"channel_id": 3, "channel_name": "Google Search & Shopping", "avg_cac_pkr": 1150.00},
    {"channel_id": 4, "channel_name": "WhatsApp Broadcast & Organic", "avg_cac_pkr": 180.00},
    {"channel_id": 5, "channel_name": "Daraz / Affiliate Referral", "avg_cac_pkr": 490.00}
]
df_channels = pd.DataFrame(channels)
df_channels.to_csv("data/dim_channels.csv", index=False)

# --- 2. Dimension: Product Catalog (PKR Pricing & COGS) ---
products = [
    {"product_id": 201, "sku": "PK-APP-01", "product_name": "Unstitched Lawn 3-Piece Suit", "category": "Apparel", "unit_cost_pkr": 2100.00, "retail_price_pkr": 4490.00},
    {"product_id": 202, "sku": "PK-APP-02", "product_name": "Men's Vintage Utility Jacket", "category": "Apparel", "unit_cost_pkr": 2800.00, "retail_price_pkr": 5890.00},
    {"product_id": 203, "sku": "PK-ELC-01", "product_name": "ANC Wireless Earbuds Pro", "category": "Electronics", "unit_cost_pkr": 3200.00, "retail_price_pkr": 6499.00},
    {"product_id": 204, "sku": "PK-ELC-02", "product_name": "20,000mAh Fast Power Bank", "category": "Electronics", "unit_cost_pkr": 2400.00, "retail_price_pkr": 4950.00},
    {"product_id": 205, "sku": "PK-FRG-01", "product_name": "Oud & Amber Extrait 100ml", "category": "Fragrances", "unit_cost_pkr": 1650.00, "retail_price_pkr": 3850.00},
    {"product_id": 206, "sku": "PK-FIT-01", "product_name": "Whey Isolate Protein 2lbs", "category": "Health & Fitness", "unit_cost_pkr": 6800.00, "retail_price_pkr": 10500.00},
    {"product_id": 207, "sku": "PK-ACC-01", "product_name": "Full-Grain Leather Wallet", "category": "Accessories", "unit_cost_pkr": 950.00, "retail_price_pkr": 2250.00}
]
df_products = pd.DataFrame(products)
df_products.to_csv("data/dim_products.csv", index=False)

# --- 3. Dimension: Customers across Major Pakistani Cities ---
num_customers = 4000
cities = ["Lahore", "Karachi", "Islamabad", "Faisalabad", "Multan", "Rawalpindi", "Peshawar"]
city_weights = [0.30, 0.32, 0.14, 0.08, 0.06, 0.06, 0.04]

customers = []
for cid in range(10001, 10001 + num_customers):
    ch = df_channels.sample(1).iloc[0]
    customers.append({
        "customer_id": cid,
        "city": np.random.choice(cities, p=city_weights),
        "acquisition_channel_id": ch["channel_id"],
        "acquisition_date": (datetime(2025, 1, 1) + timedelta(days=int(np.random.randint(0, 330)))).strftime("%Y-%m-%d")
    })
df_customers = pd.DataFrame(customers)
df_customers.to_csv("data/dim_customers.csv", index=False)

# --- 4. Fact: E-Commerce Sessions & Conversion Funnel (60,000 Sessions) ---
num_sessions = 60000
payment_methods = ["COD", "JazzCash", "EasyPaisa", "Debit/Credit Card", "Raast"]
payment_weights = [0.68, 0.12, 0.10, 0.07, 0.03]

sessions = []
order_items = []
order_counter = 500001

for sess_id in range(1, num_sessions + 1):
    cust = df_customers.sample(1).iloc[0]
    acq_dt = datetime.strptime(cust["acquisition_date"], "%Y-%m-%d")
    sess_dt = acq_dt + timedelta(days=int(np.random.randint(0, 120)), minutes=int(np.random.randint(0, 1440)))
    
    viewed_product = np.random.choice([1, 0], p=[0.78, 0.22])
    added_to_cart = np.random.choice([1, 0], p=[0.42, 0.58]) if viewed_product else 0
    reached_checkout = np.random.choice([1, 0], p=[0.62, 0.38]) if added_to_cart else 0
    
    pay_method = np.random.choice(payment_methods, p=payment_weights) if reached_checkout else ""
    
    if reached_checkout:
        conv_prob = 0.72 if pay_method == "COD" else 0.84
        completed_order = np.random.choice([1, 0], p=[conv_prob, 1 - conv_prob])
    else:
        completed_order = 0

    order_id = None
    delivery_status = ""
    
    if completed_order:
        order_id = order_counter
        order_counter += 1
        
        rto_prob = 0.18 if pay_method == "COD" else 0.03
        delivery_status = np.random.choice(["Returned_RTO", "Delivered"], p=[rto_prob, 1 - rto_prob])
        
        basket_size = np.random.choice([1, 2, 3], p=[0.65, 0.27, 0.08])
        chosen_products = df_products.sample(basket_size, replace=False)
        
        for _, prod in chosen_products.iterrows():
            qty = np.random.choice([1, 2], p=[0.88, 0.12])
            gross_pkr = round(prod["retail_price_pkr"] * qty, 2)
            cogs_pkr = round(prod["unit_cost_pkr"] * qty, 2)
            shipping_fee_pkr = 250.00 if gross_pkr < 5000 else 0.00
            
            order_items.append({
                "order_item_id": len(order_items) + 1,
                "order_id": order_id,
                "session_id": sess_id,
                "customer_id": cust["customer_id"],
                "product_id": prod["product_id"],
                "quantity": qty,
                "gross_revenue_pkr": gross_pkr,
                "cogs_pkr": cogs_pkr,
                "shipping_fee_pkr": shipping_fee_pkr,
                "net_margin_pkr": round((gross_pkr - cogs_pkr - 320.0) if delivery_status == "Delivered" else (-380.0), 2)
            })

    sessions.append({
        "session_id": sess_id,
        "session_timestamp": sess_dt.strftime("%Y-%m-%d %H:%M:%S"),
        "customer_id": cust["customer_id"],
        "channel_id": cust["acquisition_channel_id"],
        "viewed_product": viewed_product,
        "added_to_cart": added_to_cart,
        "reached_checkout": reached_checkout,
        "completed_order": completed_order,
        "order_id": order_id if order_id else "",
        "payment_method": pay_method,
        "delivery_status": delivery_status
    })

df_sessions = pd.DataFrame(sessions)
df_order_items = pd.DataFrame(order_items)

df_sessions.to_csv("data/fact_funnel_sessions.csv", index=False)
df_order_items.to_csv("data/fact_order_items.csv", index=False)

print("Generated Pakistani E-Commerce Dataset:")
print(f" - {len(df_customers):,} Customers across 7 Pakistani cities")
print(f" - {len(df_sessions):,} Funnel Sessions")
print(f" - {len(df_order_items):,} Order Line Items (PKR)")
