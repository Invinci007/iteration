
WITH
  MarkNegativeLBF AS (
    SELECT
      *,
      FIRST_VALUE(CASE WHEN LOAD_CELL_LBF < 0 THEN MACHINE_SENSOR_TS_UTC ELSE NULL END IGNORE NULLS) OVER (
        PARTITION BY
          PLANT,
          MACHINE_NUMBER,
          IGNITION_RUN_NUMBER
        ORDER BY
          MACHINE_SENSOR_TS_UTC
      ) AS first_negative_lbf_ts
    FROM
      engineering_etl_dev.work_space.oi_run_num_618_wi_shift
  ),
  ImputeValues AS (
    SELECT
      *,
      LAST_VALUE(OI_RUN_NBR IGNORE NULLS) OVER (
        PARTITION BY
          PLANT,
          MACHINE_NUMBER,
          IGNITION_RUN_NUMBER
        ORDER BY
          MACHINE_SENSOR_TS_UTC
      ) AS imputed_oi_run_nbr,
      LAST_VALUE(DATE_TIME_IN_UTC IGNORE NULLS) OVER (
        PARTITION BY
          PLANT,
          MACHINE_NUMBER,
          IGNITION_RUN_NUMBER
        ORDER BY
          MACHINE_SENSOR_TS_UTC
      ) AS imputed_date_time_in_utc,
      LAST_VALUE(DATE_TIME_OUT_UTC IGNORE NULLS) OVER (
        PARTITION BY
          PLANT,
          MACHINE_NUMBER,
          IGNITION_RUN_NUMBER
        ORDER BY
          MACHINE_SENSOR_TS_UTC
      ) AS imputed_date_time_out_utc
    FROM
      MarkNegativeLBF
  )
SELECT
  SHIFT,
  MACHINE_UNIQUE_ID,
  PLANT,
  MACHINE_NUMBER,
  MACHINE_SENSOR_TS_UTC,
  CASE
    WHEN
      OI_RUN_NBR IS NULL AND (
        first_negative_lbf_ts IS NULL
        OR MACHINE_SENSOR_TS_UTC < first_negative_lbf_ts
      )
      THEN imputed_date_time_in_utc
    ELSE DATE_TIME_IN_UTC
  END AS DATE_TIME_IN_UTC,
  CASE
    WHEN
      OI_RUN_NBR IS NULL AND (
        first_negative_lbf_ts IS NULL
        OR MACHINE_SENSOR_TS_UTC < first_negative_lbf_ts
      )
      THEN imputed_date_time_out_utc
    ELSE DATE_TIME_OUT_UTC
  END AS DATE_TIME_OUT_UTC,
  CASE
    WHEN
      OI_RUN_NBR IS NULL AND (
        first_negative_lbf_ts IS NULL
        OR MACHINE_SENSOR_TS_UTC < first_negative_lbf_ts
      )
      THEN imputed_oi_run_nbr
    ELSE OI_RUN_NBR
  END AS OI_RUN_NBR,
  LOAD_CELL_LBF,
  RAM_POS_IN,
  RAM_SPEED,
  MACHINE_STATE_NBR,
  PLANT_TIMEZONE,
  OPN,
  JOB_NBR,
  IGNITION_RUN_NUMBER,
  OPN_PER,
  JOB
FROM
  ImputeValues
ORDER BY
  PLANT,
  MACHINE_NUMBER,
  MACHINE_SENSOR_TS_UTC;
