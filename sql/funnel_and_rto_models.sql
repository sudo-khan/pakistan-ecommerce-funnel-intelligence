-- ====================================================================
-- MODEL 1: Multi-City Conversion Funnel & Stage Drop-Off Analysis
-- ====================================================================
WITH city_funnel AS (
    SELECT 
        c.city,
        COUNT(s.session_id) AS total_sessions,
        SUM(s.viewed_product) AS product_views,
        SUM(s.added_to_cart) AS cart_adds,
        SUM(s.reached_checkout) AS checkouts,
        SUM(s.completed_order) AS completed_orders
    FROM fact_funnel_sessions s
    JOIN dim_customers c ON s.customer_id = c.customer_id
    GROUP BY c.city
)
SELECT 
    city,
    total_sessions,
    ROUND((product_views::NUMERIC / total_sessions) * 100, 2) AS view_rate_pct,
    ROUND((cart_adds::NUMERIC / NULLIF(product_views, 0)) * 100, 2) AS view_to_cart_pct,
    ROUND((checkouts::NUMERIC / NULLIF(cart_adds, 0)) * 100, 2) AS cart_to_checkout_pct,
    ROUND((completed_orders::NUMERIC / total_sessions) * 100, 2) AS overall_cvr_pct
FROM city_funnel
ORDER BY total_sessions DESC;

-- ====================================================================
-- MODEL 2: COD vs. Prepaid RTO Leakage & Net Margin Realization (PKR)
-- ====================================================================
WITH order_financials AS (
    SELECT 
        s.payment_method,
        s.delivery_status,
        COUNT(DISTINCT s.order_id) AS total_orders,
        SUM(i.gross_revenue_pkr) AS gross_gmv_pkr,
        SUM(i.net_margin_pkr) AS realized_net_margin_pkr
    FROM fact_funnel_sessions s
    JOIN fact_order_items i ON s.order_id = i.order_id
    WHERE s.completed_order = 1
    GROUP BY s.payment_method, s.delivery_status
),
payment_summary AS (
    SELECT 
        payment_method,
        SUM(total_orders) AS orders_placed,
        SUM(CASE WHEN delivery_status = 'Returned_RTO' THEN total_orders ELSE 0 END) AS rto_orders,
        SUM(gross_gmv_pkr) AS total_gmv_pkr,
        SUM(realized_net_margin_pkr) AS net_profit_pkr
    FROM order_financials
    GROUP BY payment_method
)
SELECT 
    payment_method,
    orders_placed,
    rto_orders,
    ROUND((rto_orders::NUMERIC / orders_placed) * 100, 2) AS rto_rate_pct,
    total_gmv_pkr,
    net_profit_pkr,
    ROUND((net_profit_pkr / NULLIF(total_gmv_pkr, 0)) * 100, 2) AS net_margin_pct
FROM payment_summary
ORDER BY orders_placed DESC;

-- ====================================================================
-- MODEL 3: Channel LTV:CAC Unit Economics (PKR)
-- ====================================================================
WITH customer_ltv AS (
    SELECT 
        c.acquisition_channel_id,
        c.customer_id,
        COALESCE(SUM(CASE WHEN s.delivery_status = 'Delivered' THEN i.net_margin_pkr ELSE 0 END), 0) AS realized_ltv_pkr
    FROM dim_customers c
    LEFT JOIN fact_funnel_sessions s ON c.customer_id = s.customer_id AND s.completed_order = 1
    LEFT JOIN fact_order_items i ON s.order_id = i.order_id
    GROUP BY c.acquisition_channel_id, c.customer_id
)
SELECT 
    ch.channel_name,
    COUNT(l.customer_id) AS acquired_customers,
    ch.avg_cac_pkr,
    ROUND(AVG(l.realized_ltv_pkr), 2) AS avg_realized_ltv_pkr,
    ROUND(AVG(l.realized_ltv_pkr) / NULLIF(ch.avg_cac_pkr, 0), 2) AS ltv_to_cac_ratio
FROM customer_ltv l
JOIN dim_channels ch ON l.acquisition_channel_id = ch.channel_id
GROUP BY ch.channel_name, ch.avg_cac_pkr
ORDER BY ltv_to_cac_ratio DESC;
