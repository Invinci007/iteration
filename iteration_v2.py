# Python script for iterating and appending data in Dataiku

import dataiku
import pandas as pd
import numpy as np # Added numpy as it's often used with pandas
from dataiku import pandasutils as pdu # Included as it was in original notebook
from datetime import datetime
# from dataiku_logger import DataikuLogger # Commented out, uncomment if specific logging is needed
# import time # Commented out, uncomment if used
# from incremental_helper import get_current_eastern_time_formatted # Commented out, specific to project

# Initialize Dataiku API client and project
client = dataiku.api_client()
project = client.get_project(dataiku.default_project_key())

print("iteration_v2.py: Imports complete.")

# Load Datasets
tstamps = dataiku.Dataset("ANCILLARY_RAW_MAX_TSTAMPS_INC_LOAD_TEST")
tstamps_df = tstamps.get_dataframe()

iteration_ds = dataiku.Dataset("RAW_ANCILLARY_DATA_ITERATION") # Renamed to avoid confusion with DataFrame
iteration_df_schema_ref = iteration_ds.get_dataframe() # Load for schema reference if needed, not for direct modification for append

# Load project variables
variables = project.get_variables()
tbl_tstamp_records_json = variables["standard"]["v_table_count_list"]
# Assuming v_table_count_list is a JSON string representing a list of records
# If it's already a list of dicts, direct pd.DataFrame might work.
# If it's a string that pandas can parse (like CSV string), use pd.read_csv(io.StringIO(tbl_tstamp_records_json))
# For now, assuming it's a list of dictionaries as was implied by pd.DataFrame(tbl_tstamp_records)
tbl_pre_lst_ld_df = pd.DataFrame(tbl_tstamp_records_json) # Ensure this matches structure of v_table_count_list

# Perform merges
join_stack_iteration = pd.merge(tbl_pre_lst_ld_df, tstamps_df, left_on=['table', 'site'], right_on=['original_dataset', 'SITE'], how='left')
join_stack_iteration_full = pd.merge(join_stack_iteration, iteration_df_schema_ref, left_on=['table', 'site'], right_on=['ORIGINAL_DATASET', 'SITE'], how='left')

print("iteration_v2.py: DataFrame loading and preparation complete.")
# print("Sample of join_stack_iteration_full:") # Optional: keep if needed for debugging when run
# print(join_stack_iteration_full.head())

# Main processing loop
new_iteration_rows = []

for t in join_stack_iteration_full.itertuples():
    # Calculate split_month_str for comparison
    # Ensure t.table is a string and has at least two underscores
    table_parts = t.table.split('_')
    if len(table_parts) >= 2:
        split_month_str = f"{table_parts[-2]}_{table_parts[-1]}"
    else:
        # Handle cases where table name doesn't match expected format
        split_month_str = "unknown_format"
        print(f"Warning: Table name {t.table} does not have expected 'YYYY_MM' suffix format.")

    current_yyyy_mm = datetime.now().strftime("%Y_%m")

    # Conditional logic from notebook cell [22]
    if (t.count_x == 0) & (pd.isna(t.t_stamp_max)): # Condition from cell [22]
        print(f"Table is missing in ANCILLARY_RAW_MAX_TSTAMPS_INC_LOAD_TEST {t.table}")
        new_row_data = {
            'ORIGINAL_DATASET': t.table,  # Ensure these keys match schema of RAW_ANCILLARY_DATA_ITERATION
            'SITE': t.site,
            'ITERATION': 1,
            'LAST_RUN_DATE': datetime.now().date().isoformat()
        }
        new_iteration_rows.append(new_row_data)
        print(f"Prepared to add to RAW_ANCILLARY_DATA_ITERATION: {new_row_data}")
    elif (t.count_x == 0) & (hasattr(t, 'ORIGINAL_DATASET') and t.ORIGINAL_DATASET == t.table) & (hasattr(t, 'ITERATION') and pd.notna(t.ITERATION) and t.ITERATION >= 1.0):
        print(f"Table is having zero count but it present iteration {t.table}")
    elif split_month_str == current_yyyy_mm: # Corrected comparison using string
        print(f"Table is from present month so keep the iteration as 0 for table - {t.table}")
    elif hasattr(t, 'count_y') and pd.notna(t.count_y) and t.count_x == t.count_y:
        print(f"Table count is same before and after the load {t.table}")
    elif hasattr(t, 'count_y') and pd.notna(t.count_y) and t.count_x < t.count_y:
        print(f"Table count changed and the old count is {t.count_x} and the current count is {t.count_y}")
    else:
        print(f"Table present in ANCILLARY_RAW_MAX_TSTAMPS_INC_LOAD_TEST {t.table}")

print("iteration_v2.py: Main processing loop complete.")

# Append collected new rows to the Dataiku Dataset
if new_iteration_rows:
    new_rows_df = pd.DataFrame(new_iteration_rows)

    # Optional: Ensure column order/names match the target dataset schema.
    # This is important if the order from DataFrame creation is not guaranteed
    # or if only a subset of columns from new_rows_df should be written.
    # Example:
    # target_dataset_columns = ['ORIGINAL_DATASET', 'SITE', 'ITERATION', 'LAST_RUN_DATE'] # Define based on actual schema
    # new_rows_df = new_rows_df[target_dataset_columns]

    iteration_ds_to_write = dataiku.Dataset("RAW_ANCILLARY_DATA_ITERATION")
    iteration_ds_to_write.write_with_schema(new_rows_df) # Appends by default if dataset exists and dropAndCreate=False (default)
    print(f"Successfully appended {len(new_rows_df)} new rows to RAW_ANCILLARY_DATA_ITERATION.")
else:
    print("No new rows were generated to append to RAW_ANCILLARY_DATA_ITERATION.")

print("iteration_v2.py: Script finished.")
