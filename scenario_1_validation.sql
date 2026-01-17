
-- This query is designed to be run on the output of the main imputation query
-- to validate that the logic was applied correctly.

WITH
  TransformedData AS (
    -- This CTE should be replaced with the actual transformed data.
    -- For testing purposes, you can manually insert the transformed data here.
    -- In a production environment, you would run this on the table that
    -- stores the output of the main imputation query.
    SELECT
      *
    FROM
      engineering_etl_dev.work_space.oi_run_num_618_wi_shift_transformed -- Replace with the actual transformed table name
  ),
  OriginalData AS (
    -- This CTE holds the original data for comparison.
    SELECT
      *
    FROM
      engineering_etl_dev.work_space.oi_run_num_618_wi_shift
  ),
  Validation AS (
    SELECT
      o.PLANT,
      o.MACHINE_NUMBER,
      o.MACHINE_SENSOR_TS_UTC,
      o.OI_RUN_NBR AS original_oi_run_nbr,
      t.OI_RUN_NBR AS transformed_oi_run_nbr,
      o.LOAD_CELL_LBF
    FROM
      OriginalData o
      JOIN TransformedData t
      ON o.PLANT = t.PLANT
      AND o.MACHINE_NUMBER = t.MACHINE_NUMBER
      AND o.MACHINE_SENSOR_TS_UTC = t.MACHINE_SENSOR_TS_UTC
  )
SELECT
  SUM(CASE WHEN original_oi_run_nbr IS NULL AND transformed_oi_run_nbr IS NOT NULL THEN 1 ELSE 0 END) AS imputed_rows_count,
  SUM(CASE WHEN original_oi_run_nbr IS NULL AND transformed_oi_run_nbr IS NOT NULL AND LOAD_CELL_LBF >= 0 THEN 1 ELSE 0 END) AS correctly_imputed_rows_count,
  SUM(CASE WHEN original_oi_run_nbr IS NULL AND transformed_oi_run_nbr IS NOT NULL AND LOAD_CELL_LBF < 0 THEN 1 ELSE 0 END) AS incorrectly_imputed_rows_count
FROM
  Validation;
