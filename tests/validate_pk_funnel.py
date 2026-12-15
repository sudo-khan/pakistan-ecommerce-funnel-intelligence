import pandas as pd

def validate():
    print("Running Pakistani E-Commerce & Funnel Data Contract Assertions...")
    df_cust = pd.read_csv("data/dim_customers.csv")
    df_prod = pd.read_csv("data/dim_products.csv")
    df_sess = pd.read_csv("data/fact_funnel_sessions.csv")
    df_items = pd.read_csv("data/fact_order_items.csv")

    assert df_cust["customer_id"].is_unique, "Failed: Duplicate customer_id."
    assert df_sess["session_id"].is_unique, "Failed: Duplicate session_id."
    assert set(df_items["product_id"]).issubset(set(df_prod["product_id"])), "Failed: Invalid product_id in orders."

    invalid_cart = df_sess[(df_sess["added_to_cart"] == 1) & (df_sess["viewed_product"] == 0)]
    assert len(invalid_cart) == 0, "Failed: Funnel violation (added_to_cart without viewed_product)."

    invalid_checkout = df_sess[(df_sess["reached_checkout"] == 1) & (df_sess["added_to_cart"] == 0)]
    assert len(invalid_checkout) == 0, "Failed: Funnel violation (reached_checkout without added_to_cart)."

    invalid_order = df_sess[(df_sess["completed_order"] == 1) & (df_sess["reached_checkout"] == 0)]
    assert len(invalid_order) == 0, "Failed: Funnel violation (completed_order without reached_checkout)."

    assert (df_items["gross_revenue_pkr"] > 0).all(), "Failed: Non-positive gross PKR revenue."

    print("All 7 Funnel & Financial Data Contract Gates Passed!")

if __name__ == "__main__":
    validate()
