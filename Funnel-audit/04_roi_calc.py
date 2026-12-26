import sqlite3
import pandas as pd

conn = sqlite3.connect("funnel.db")

funnel = pd.read_sql("""
    SELECT
        device,
        COUNT(DISTINCT CASE WHEN step = 'view' THEN session_id END) AS views,
        COUNT(DISTINCT CASE WHEN step = 'add_to_cart' THEN session_id END) AS carts,
        COUNT(DISTINCT CASE WHEN step = 'begin_checkout' THEN session_id END) AS checkouts,
        COUNT(DISTINCT CASE WHEN step = 'purchase' THEN session_id END) AS purchases,
        SUM(CASE WHEN step = 'purchase' THEN order_value ELSE 0 END) AS revenue
    FROM events_clean
    GROUP BY device
""", conn)

funnel["checkout_to_buy_rate"] = funnel["purchases"] / funnel["checkouts"]
funnel["aov"] = funnel["revenue"] / funnel["purchases"].replace(0, 1)

mobile = funnel[funnel["device"] == "mobile"].iloc[0]
desktop = funnel[funnel["device"] == "desktop"].iloc[0]

# Conservative scenario: close 25% of the checkout-to-purchase gap
gap = max(0.0, desktop["checkout_to_buy_rate"] - mobile["checkout_to_buy_rate"])
target_rate = mobile["checkout_to_buy_rate"] + 0.25 * gap
extra_purchases = max(0.0, (target_rate - mobile["checkout_to_buy_rate"]) * mobile["checkouts"])
est_lift = extra_purchases * mobile["aov"]

print(funnel.to_string(index=False))
print(f"\nMobile checkout->buy: {mobile['checkout_to_buy_rate']:.1%}")
print(f"Desktop checkout->buy: {desktop['checkout_to_buy_rate']:.1%}")
print(f"Est. extra mobile purchases (25% gap closure): {extra_purchases:.1f}")
print(f"Est. revenue lift: €/{est_lift:,.2f} (use your currency label)")
conn.close()
