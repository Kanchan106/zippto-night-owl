
-- ============================================================
-- ZIPPTO NIGHT OWL
-- SQL ANSWERS: 12 BUSINESS QUESTIONS
-- SQL Engine: DuckDB
-- Timezone: Asia/Kolkata (IST)
-- ============================================================

-- DATA SOURCES
-- Cleaned delivered orders: data/processed/delivered_orders.csv
-- Refund transactions: data/processed/refunds.csv
-- Contribution margin: data/processed/contribution_margin_orders.csv
-- Raw orders: data/raw/orders.csv

-- Q1. How many delivered orders remain after cleaning
-- across the full 16-week dataset?

SELECT
    COUNT(*) AS cleaned_delivered_orders
FROM read_csv_auto('data/processed/delivered_orders.csv');


-- ============================================================
-- Q2. NET GMV BY CITY SINCE LAUNCH
-- Net GMV = Delivered GMV + Negative Refund GMV
-- Launch date: 28 September 2026, 00:00 IST
-- ============================================================

WITH post_launch_orders AS (
    SELECT
        order_id,
        city,
        gmv
    FROM read_csv_auto('data/processed/delivered_orders.csv')
    WHERE CAST(created_at_ist AS TIMESTAMPTZ)
          >= TIMESTAMPTZ '2026-09-28 00:00:00+05:30'
),

refund_totals AS (
    SELECT
        original_order_id,
        SUM(gmv) AS refund_gmv
    FROM read_csv_auto('data/processed/refunds.csv')
    GROUP BY original_order_id
)

SELECT
    o.city,
    COUNT(*) AS delivered_orders,
    ROUND(SUM(o.gmv), 2) AS gross_gmv,
    ROUND(SUM(COALESCE(r.refund_gmv, 0)), 2) AS refund_gmv,
    ROUND(
        SUM(o.gmv) + SUM(COALESCE(r.refund_gmv, 0)),
        2
    ) AS net_gmv
FROM post_launch_orders o
LEFT JOIN refund_totals r
    ON o.order_id = r.original_order_id
GROUP BY o.city
ORDER BY net_gmv DESC;



-- ============================================================
-- Q3. SHARE OF NIGHT ORDERS SINCE LAUNCH
-- Night = 00:00 to 03:59 IST
-- ============================================================

SELECT
    COUNT(*) AS total_delivered_orders,

    SUM(
        CASE
            WHEN order_hour >= 0 AND order_hour < 4
            THEN 1
            ELSE 0
        END
    ) AS night_orders,

    ROUND(
        100.0 * SUM(
            CASE
                WHEN order_hour >= 0 AND order_hour < 4
                THEN 1
                ELSE 0
            END
        ) / COUNT(*),
        2
    ) AS night_order_share_pct

FROM read_csv_auto('data/processed/delivered_orders.csv')

WHERE CAST(created_at_ist AS TIMESTAMPTZ)
      >= TIMESTAMPTZ '2026-09-28 00:00:00+05:30';




-- ============================================================
-- Q4. AOV: NIGHT VS DAY SINCE LAUNCH
-- ============================================================

WITH classified_orders AS (
    SELECT
        CASE
            WHEN order_hour >= 0 AND order_hour < 4
            THEN 'Night'
            ELSE 'Day'
        END AS period,
        gmv
    FROM read_csv_auto('data/processed/delivered_orders.csv')
    WHERE CAST(created_at_ist AS TIMESTAMPTZ)
          >= TIMESTAMPTZ '2026-09-28 00:00:00+05:30'
)

SELECT
    period AS hour_band,
    COUNT(*) AS delivered_orders,
    ROUND(SUM(gmv), 2) AS total_gmv,
    ROUND(SUM(gmv) / COUNT(*), 2) AS aov
FROM classified_orders
GROUP BY period
ORDER BY
    CASE WHEN period = 'Night' THEN 1 ELSE 2 END;



-- ============================================================
-- Q5. ON-TIME DELIVERY: NIGHT VS DAY
-- On-time = delivered_minutes <= promised_minutes
-- ============================================================

WITH classified_orders AS (
    SELECT
        CASE
            WHEN order_hour >= 0 AND order_hour < 4
            THEN 'Night'
            ELSE 'Day'
        END AS period,

        promised_minutes,
        delivered_minutes

    FROM read_csv_auto('data/processed/delivered_orders.csv')

    WHERE CAST(created_at_ist AS TIMESTAMPTZ)
          >= TIMESTAMPTZ '2026-09-28 00:00:00+05:30'
)

SELECT
    period AS hour_band,

    COUNT(*) AS total_orders,

    SUM(
        CASE
            WHEN delivered_minutes <= promised_minutes
            THEN 1
            ELSE 0
        END
    ) AS on_time_orders,

    ROUND(
        100.0 * SUM(
            CASE
                WHEN delivered_minutes <= promised_minutes
                THEN 1
                ELSE 0
            END
        ) / COUNT(*),
        2
    ) AS on_time_percentage

FROM classified_orders

GROUP BY period

ORDER BY
    CASE WHEN period = 'Night' THEN 1 ELSE 2 END;



-- ============================================================
-- Q6. CONTRIBUTION MARGIN PER ORDER: NIGHT VS DAY
-- Contribution = Net revenue - Rider cost
--               - Packaging cost - Store cost allocation
-- ============================================================

SELECT
    hour_band,

    COUNT(*) AS delivered_orders,

    ROUND(SUM(contribution), 2) AS total_contribution,

    ROUND(AVG(contribution), 2) AS contribution_per_order

FROM read_csv_auto(
    'data/processed/contribution_margin_orders.csv'
)

GROUP BY hour_band

ORDER BY
    CASE WHEN hour_band = 'Night' THEN 1 ELSE 2 END;


-- ============================================================
-- Q7. CITY WITH MOST NEGATIVE NIGHT CONTRIBUTION PER ORDER
-- ============================================================

SELECT
    city,

    COUNT(*) AS night_orders,

    ROUND(SUM(contribution), 2) AS total_contribution,

    ROUND(AVG(contribution), 2) AS contribution_per_night_order

FROM read_csv_auto(
    'data/processed/contribution_margin_orders.csv'
)

WHERE hour_band = 'Night'

GROUP BY city

ORDER BY contribution_per_night_order ASC;


-- ============================================================
-- Q8. NIGHT REPEAT RATE SINCE LAUNCH
-- Repeat customer = 2 or more night delivered orders
-- ============================================================

WITH customer_night_orders AS (
    SELECT
        customer_id,
        COUNT(*) AS night_order_count

    FROM read_csv_auto(
        'data/processed/delivered_orders.csv'
    )

    WHERE order_hour >= 0
      AND order_hour < 4
      AND CAST(created_at_ist AS TIMESTAMPTZ)
          >= TIMESTAMPTZ '2026-09-28 00:00:00+05:30'

    GROUP BY customer_id
)

SELECT
    COUNT(*) AS customers_with_night_orders,

    SUM(
        CASE
            WHEN night_order_count >= 2 THEN 1
            ELSE 0
        END
    ) AS repeat_night_customers,

    ROUND(
        100.0 * SUM(
            CASE
                WHEN night_order_count >= 2 THEN 1
                ELSE 0
            END
        ) / COUNT(*),
        2
    ) AS night_repeat_rate_pct

FROM customer_night_orders;


-- ============================================================
-- Q9. REFUND RATE: NIGHT VS DAY
-- Refunds are attributed to their original delivered orders.
-- ============================================================

WITH post_launch_orders AS (
    SELECT
        order_id,
        order_hour,
        gmv
    FROM read_csv_auto(
        'data/processed/delivered_orders.csv'
    )
    WHERE CAST(created_at_ist AS TIMESTAMPTZ)
          >= TIMESTAMPTZ '2026-09-28 00:00:00+05:30'
),

refund_totals AS (
    SELECT
        original_order_id,
        SUM(gmv) AS refund_gmv
    FROM read_csv_auto(
        'data/processed/refunds.csv'
    )
    GROUP BY original_order_id
),

order_refunds AS (
    SELECT
        CASE
            WHEN o.order_hour >= 0 AND o.order_hour < 4
            THEN 'Night'
            ELSE 'Day'
        END AS period,

        o.gmv,
        COALESCE(r.refund_gmv, 0) AS refund_gmv

    FROM post_launch_orders o

    LEFT JOIN refund_totals r
        ON o.order_id = r.original_order_id
)

SELECT
    period AS hour_band,

    ROUND(SUM(gmv), 2) AS delivered_gmv,

    ROUND(SUM(refund_gmv), 2) AS refund_gmv,

    ROUND(
        100.0 * ABS(SUM(refund_gmv)) / SUM(gmv),
        2
    ) AS refund_rate_pct

FROM order_refunds

GROUP BY period

ORDER BY
    CASE WHEN period = 'Night' THEN 1 ELSE 2 END;


-- ============================================================
-- Q10. EXTRA DUPLICATE ROWS IN RAW DATA
-- Extra rows = Total rows - Unique order IDs
-- ============================================================

SELECT
    COUNT(*) AS raw_total_rows,

    COUNT(DISTINCT order_id) AS unique_order_ids,

    COUNT(*) - COUNT(DISTINCT order_id)
        AS extra_duplicate_rows

FROM read_csv_auto('data/raw/orders.csv');



-- ============================================================
-- Q11. RAW ROWS WITH UTC-STAMPED TIMESTAMPS
-- Read all columns as VARCHAR to preserve original text.
-- ============================================================

SELECT
    COUNT(*) AS total_raw_rows,

    SUM(
        CASE
            WHEN TRIM(created_at) LIKE '%Z'
            THEN 1
            ELSE 0
        END
    ) AS utc_stamped_rows

FROM read_csv(
    'data/raw/orders.csv',
    all_varchar = true
);


-- ============================================================
-- Q12. EXPERIMENT: NIGHT ORDERS PER ASSIGNED USER
-- Compare free_delivery vs control.
-- Denominator includes ALL assigned users, including zero-order users.
-- ============================================================

WITH assigned_users AS (
    SELECT
        customer_id,
        experiment_group
    FROM read_csv_auto(
        'data/raw/experiment_assignment.csv'
    )
),

night_orders AS (
    SELECT
        customer_id,
        COUNT(*) AS night_order_count
    FROM read_csv_auto(
        'data/processed/delivered_orders.csv'
    )
    WHERE order_hour >= 0
      AND order_hour < 4
      AND CAST(created_at_ist AS TIMESTAMPTZ)
          >= TIMESTAMPTZ '2026-09-28 00:00:00+05:30'
    GROUP BY customer_id
),

user_metrics AS (
    SELECT
        a.customer_id,
        a.experiment_group,
        COALESCE(n.night_order_count, 0) AS night_order_count
    FROM assigned_users a
    LEFT JOIN night_orders n
        ON a.customer_id = n.customer_id
),

group_metrics AS (
    SELECT
        experiment_group,
        COUNT(*) AS assigned_users,
        SUM(night_order_count) AS total_night_orders,
        AVG(night_order_count) AS night_orders_per_user
    FROM user_metrics
    GROUP BY experiment_group
)

SELECT
    experiment_group,
    assigned_users,
    total_night_orders,
    ROUND(night_orders_per_user, 4) AS night_orders_per_user,

    ROUND(
        100.0 * (
            MAX(
                CASE WHEN experiment_group = 'free_delivery'
                     THEN night_orders_per_user END
            ) OVER ()
            -
            MAX(
                CASE WHEN experiment_group = 'control'
                     THEN night_orders_per_user END
            ) OVER ()
        )
        /
        MAX(
            CASE WHEN experiment_group = 'control'
                 THEN night_orders_per_user END
        ) OVER (),
        2
    ) AS lift_pct_vs_control

FROM group_metrics
ORDER BY
    CASE
        WHEN experiment_group = 'control' THEN 1
        WHEN experiment_group = 'free_delivery' THEN 2
        ELSE 3
    END;
