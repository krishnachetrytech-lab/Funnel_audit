SELECT
    device,
    COUNT(DISTINCT CASE WHEN step = 'view' THEN session_id END) AS views,
    COUNT(DISTINCT CASE WHEN step = 'add_to_cart' THEN session_id END) AS carts,
    COUNT(DISTINCT CASE WHEN step = 'begin_checkout' THEN session_id END) AS checkouts,
    COUNT(DISTINCT CASE WHEN step = 'purchase' THEN session_id END) AS purchases
FROM events_clean
GROUP BY device;
