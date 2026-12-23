import pandas as pd


def test_primary_keys_and_referential_integrity():
    df_cust = pd.read_csv("data/dim_customers.csv")
    df_prod = pd.read_csv("data/dim_products.csv")
    df_sess = pd.read_csv("data/fact_funnel_sessions.csv")
    df_items = pd.read_csv("data/fact_order_items.csv")

    assert df_cust["customer_id"].is_unique, "Duplicate customer_id found."
    assert df_sess["session_id"].is_unique, "Duplicate session_id found."
    assert set(df_items["product_id"]).issubset(set(df_prod["product_id"])), "Invalid product_id in orders."
    assert set(df_sess["customer_id"]).issubset(set(df_cust["customer_id"])), "Invalid customer_id in sessions."


def test_funnel_monotonicity():
    df_sess = pd.read_csv("data/fact_funnel_sessions.csv")

    invalid_cart = df_sess[(df_sess["added_to_cart"] == 1) & (df_sess["viewed_product"] == 0)]
    assert len(invalid_cart) == 0, "Funnel violation: added_to_cart without viewed_product."

    invalid_checkout = df_sess[(df_sess["reached_checkout"] == 1) & (df_sess["added_to_cart"] == 0)]
    assert len(invalid_checkout) == 0, "Funnel violation: reached_checkout without added_to_cart."

    invalid_order = df_sess[(df_sess["completed_order"] == 1) & (df_sess["reached_checkout"] == 0)]
    assert len(invalid_order) == 0, "Funnel violation: completed_order without reached_checkout."


def test_positive_gross_revenue_pkr():
    df_items = pd.read_csv("data/fact_order_items.csv")
    assert (df_items["gross_revenue_pkr"] > 0).all(), "Non-positive gross PKR revenue detected."
    assert (df_items["quantity"] > 0).all(), "Non-positive item quantity detected."
