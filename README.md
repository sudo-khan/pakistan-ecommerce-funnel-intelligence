# Pakistani E-Commerce Funnel & Unit Economics Intelligence 🇵🇰

## Overview
An end-to-end analytics engineering pipeline modeling **60,000** multi-city Pakistani e-commerce sessions across **Lahore, Karachi, Islamabad, Faisalabad, Multan, Rawalpindi, and Peshawar**. Quantifies stage-by-stage conversion drop-offs, Cash-on-Delivery (COD) vs. digital prepaid (JazzCash, EasyPaisa, Raast, Card) Return-to-Origin (RTO) margin leakage, market basket product affinities, and channel LTV:CAC payback ratios in **PKR**.

## Architecture & Pipeline Layers
1. **Synthetic Data Engineering (`src/generate_pk_ecommerce_data.py`):** Models 4,000 regional customers, 7 SKU categories priced in PKR, 60,000 multi-touch funnel sessions, and order line items incorporating realistic COD vs. prepaid RTO logistics costs.
2. **Pre-Load Data Contract (`tests/validate_pk_funnel.py`):** Automated assertion gates validating primary key uniqueness, referential integrity, strict funnel monotonicity (`View -> Cart -> Checkout -> Order`), and positive PKR gross revenue bounds.
3. **PostgreSQL Data Warehouse (`sql/schema.sql`, `sql/funnel_and_rto_models.sql`):** Star-schema warehouse (`dim_channels`, `dim_products`, `dim_customers`, `fact_funnel_sessions`, `fact_order_items`) powering city funnel CVR, RTO margin erosion, and LTV:CAC SQL models.
4. **Market Basket & Visual Intelligence (`src/funnel_and_basket_analysis.py`):** Computes frequently-bought-together product bundle affinities (`data/market_basket_affinity.csv`) and generates a 4-panel executive dashboard (`pk_ecommerce_funnel_intelligence.png`).

## Key Findings
* **COD vs. Digital Prepaid RTO Gap:** Cash-on-Delivery orders exhibited an **~18% RTO rate**, eroding net margin via reverse logistics fees compared to **~3% RTO** on JazzCash, EasyPaisa, and Raast prepaid checkouts.
* **Channel Efficiency:** WhatsApp Broadcast & Organic and TikTok Shop delivered the highest realized **LTV:CAC multiples** across major urban centers.

## Repository Structure
├── data/
│   ├── dim_channels.csv                 # Acquisition channels & CAC (PKR)
│   ├── dim_customers.csv                # Multi-city Pakistani customer dimension
│   ├── dim_products.csv                 # Product catalog & COGS (PKR)
│   ├── fact_funnel_sessions.csv         # 60,000 session funnel & payment events
│   ├── fact_order_items.csv             # Order line items & net margins (PKR)
│   └── market_basket_affinity.csv       # Top co-occurring product bundles
├── sql/
│   ├── schema.sql                       # PostgreSQL DDL & indexes
│   └── funnel_and_rto_models.sql        # Funnel CVR, RTO leakage & LTV:CAC queries
├── src/
│   ├── generate_pk_ecommerce_data.py    # Multi-city e-commerce generator
│   └── funnel_and_basket_analysis.py    # Basket affinity & 4-panel visualizer
├── tests/
│   └── validate_pk_funnel.py            # Funnel monotonicity & schema contracts
├── pk_ecommerce_funnel_intelligence.png # Executive dashboard output
└── README.md
## Visualizations
![Pakistani E-Commerce Funnel Intelligence](pk_ecommerce_funnel_intelligence.png)
