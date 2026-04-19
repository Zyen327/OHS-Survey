-- SECTION 0: Core import checks

-- Latest upload summary
SELECT
    id,
    original_filename,
    uploaded_at,
    processing_status,
    total_rows_found,
    rows_inserted,
    rows_excluded
FROM dashboard_datasetupload
ORDER BY uploaded_at DESC;

-- Total upload count
SELECT COUNT(*) AS upload_count
FROM dashboard_datasetupload;

-- Total worker record count
SELECT COUNT(*) AS worker_record_count
FROM dashboard_workerrecord;

-- Q_D1 usability summary
SELECT
    qd1_is_usable_for_burden,
    COUNT(*) AS row_count
FROM dashboard_workerrecord
GROUP BY qd1_is_usable_for_burden;

-- Exposure burden tier summary
SELECT
    exposure_burden_tier,
    COUNT(*) AS row_count
FROM dashboard_workerrecord
GROUP BY exposure_burden_tier
ORDER BY exposure_burden_tier;

-- Hazard count bucket summary
SELECT
    hazard_count_bucket,
    COUNT(*) AS row_count
FROM dashboard_workerrecord
GROUP BY hazard_count_bucket
ORDER BY hazard_count_bucket;

-- Injury summary for valid Q_G2 rows
SELECT
    injury_indicator,
    COUNT(*) AS row_count
FROM dashboard_workerrecord
WHERE has_valid_qg2 = 1
GROUP BY injury_indicator;


-- SECTION 1: Grouped field summaries

-- Sleep group summary
SELECT
    short_sleep_group,
    COUNT(*) AS row_count
FROM dashboard_workerrecord
GROUP BY short_sleep_group;

-- Future work ability group summary
SELECT
    future_work_ability_group,
    COUNT(*) AS row_count
FROM dashboard_workerrecord
GROUP BY future_work_ability_group;

-- Detailed event summary
SELECT
    q_f3_cleaned,
    COUNT(*) AS row_count
FROM dashboard_workerrecord
GROUP BY q_f3_cleaned
ORDER BY row_count DESC;


-- SECTION 2: Validity linkage checks

-- Sleep validity linkage
SELECT
    has_valid_qe2,
    short_sleep_group,
    COUNT(*) AS row_count
FROM dashboard_workerrecord
GROUP BY has_valid_qe2, short_sleep_group
ORDER BY has_valid_qe2, short_sleep_group;

-- Future work ability validity linkage
SELECT
    has_valid_qh4,
    future_work_ability_group,
    COUNT(*) AS row_count
FROM dashboard_workerrecord
GROUP BY has_valid_qh4, future_work_ability_group
ORDER BY has_valid_qh4, future_work_ability_group;

-- Detailed event validity linkage
SELECT
    has_valid_qf3,
    q_f3_cleaned,
    COUNT(*) AS row_count
FROM dashboard_workerrecord
GROUP BY has_valid_qf3, q_f3_cleaned
ORDER BY has_valid_qf3, row_count DESC;


-- SECTION 3: Sample row inspection

-- Sample worker rows for burden-related fields
SELECT
    response_id,
    valid_qd1_item_count,
    missing_qd1_item_count,
    qd1_is_usable_for_burden,
    total_exposure_burden,
    monthly_or_more_hazard_count,
    hazard_count_bucket,
    exposure_burden_tier
FROM dashboard_workerrecord
LIMIT 25;

-- Sample worker rows for injury, sleep, and future work ability
SELECT
    response_id,
    q_g2_cleaned,
    injury_indicator,
    q_e2_cleaned,
    short_sleep_group,
    q_h4_cleaned,
    future_work_ability_group
FROM dashboard_workerrecord
LIMIT 25;

-- Sample worker rows for detailed event and occupation
SELECT
    response_id,
    noc2d_description_cleaned,
    q_f3_cleaned
FROM dashboard_workerrecord
LIMIT 25;


-- SECTION 4: Chart-support queries

-- Chart support: exposure burden tier counts
SELECT
    exposure_burden_tier,
    COUNT(*) AS row_count
FROM dashboard_workerrecord
WHERE qd1_is_usable_for_burden = 1
GROUP BY exposure_burden_tier
ORDER BY exposure_burden_tier;

-- Chart support: hazard count bucket counts
SELECT
    hazard_count_bucket,
    COUNT(*) AS row_count
FROM dashboard_workerrecord
WHERE qd1_is_usable_for_burden = 1
GROUP BY hazard_count_bucket
ORDER BY hazard_count_bucket;

-- Chart support: injury rate by burden tier
SELECT
    exposure_burden_tier,
    COUNT(*) AS valid_rows,
    SUM(CASE WHEN injury_indicator = 1 THEN 1 ELSE 0 END) AS injured_rows,
    ROUND(
        100.0 * SUM(CASE WHEN injury_indicator = 1 THEN 1 ELSE 0 END) / COUNT(*),
        2
    ) AS injury_rate_percent
FROM dashboard_workerrecord
WHERE qd1_is_usable_for_burden = 1
  AND has_valid_qg2 = 1
  AND exposure_burden_tier IS NOT NULL
GROUP BY exposure_burden_tier
ORDER BY exposure_burden_tier;

-- Chart support: sleep group counts
SELECT
    short_sleep_group,
    COUNT(*) AS row_count
FROM dashboard_workerrecord
WHERE has_valid_qe2 = 1
GROUP BY short_sleep_group;

-- Chart support: future work ability group counts
SELECT
    future_work_ability_group,
    COUNT(*) AS row_count
FROM dashboard_workerrecord
WHERE has_valid_qh4 = 1
GROUP BY future_work_ability_group;

-- Chart support: q_f3 event counts
SELECT
    q_f3_cleaned,
    COUNT(*) AS row_count
FROM dashboard_workerrecord
WHERE has_valid_qf3 = 1
GROUP BY q_f3_cleaned
ORDER BY row_count DESC;


-- SECTION 5: Occupation-level checks

-- Occupation counts
SELECT
    noc2d_description_cleaned,
    COUNT(*) AS row_count
FROM dashboard_workerrecord
WHERE noc2d_description_cleaned IS NOT NULL
  AND noc2d_description_cleaned <> ''
GROUP BY noc2d_description_cleaned
ORDER BY row_count DESC;

-- Occupation exposure and injury summary
SELECT
    noc2d_description_cleaned,
    COUNT(*) AS valid_rows,
    ROUND(AVG(total_exposure_burden), 2) AS avg_exposure_burden,
    SUM(CASE WHEN injury_indicator = 1 THEN 1 ELSE 0 END) AS injured_rows,
    ROUND(
        100.0 * SUM(CASE WHEN injury_indicator = 1 THEN 1 ELSE 0 END) / COUNT(*),
        2
    ) AS injury_rate_percent
FROM dashboard_workerrecord
WHERE noc2d_description_cleaned IS NOT NULL
  AND noc2d_description_cleaned <> ''
  AND has_usable_qd1 = 1
  AND has_valid_qg2 = 1
GROUP BY noc2d_description_cleaned
HAVING COUNT(*) >= 30
ORDER BY avg_exposure_burden DESC, injury_rate_percent DESC;