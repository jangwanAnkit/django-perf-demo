-- ============================================================
-- EXPLAIN ANALYZE Demo (PostgreSQL)
-- ============================================================
-- Run these against your PostgreSQL database:
--
--   psql -h localhost -U dev -d future_email_sender -f /path/to/explain_demo.sql
-- ============================================================

-- ============================================================
-- STEP 0: Ensure clean state — drop index if it exists
-- ============================================================

DROP INDEX IF EXISTS idx_perf_demo_order_status_created;


-- ============================================================
-- STEP 1: Seq Scan (before index)
-- ============================================================
-- This shows "Seq Scan on perf_demo_order" in the output.
-- Take a screenshot of this output for the blog.
-- Note the "rows=" vs "Rows Removed by Filter" values.

EXPLAIN ANALYZE
SELECT o.id, o.status, c.name
FROM perf_demo_order o
JOIN perf_demo_customer c ON o.customer_id = c.id
WHERE o.created_at > '2026-01-01'
  AND o.status IN ('pending', 'processing')
ORDER BY o.created_at DESC
LIMIT 50;


-- ============================================================
-- STEP 2: Add composite index
-- ============================================================

CREATE INDEX idx_perf_demo_order_status_created
    ON perf_demo_order (status, created_at DESC);


-- ============================================================
-- STEP 3: Index Scan (after index)
-- ============================================================
-- Same query — now shows "Index Scan" or "Bitmap Index Scan".
-- Compare the "Execution Time" with Step 1 for the before/after.

EXPLAIN ANALYZE
SELECT o.id, o.status, c.name
FROM perf_demo_order o
JOIN perf_demo_customer c ON o.customer_id = c.id
WHERE o.created_at > '2026-01-01'
  AND o.status IN ('pending', 'processing')
ORDER BY o.created_at DESC
LIMIT 50;


-- ============================================================
-- CLEANUP (optional — remove the index when done)
-- ============================================================
-- DROP INDEX idx_perf_demo_order_status_created;
