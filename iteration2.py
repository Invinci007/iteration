# Corrected code using parentheses with the bitwise '&' operator
# Assuming 'join_stack_iteration_full' is a pandas DataFrame and 'pd' is imported

# import pandas as pd # Uncomment if not imported elsewhere
# join_stack_iteration_full = pd.DataFrame() # Replace with actual DataFrame initialization

for t in join_stack_iteration_full.itertuples():
    if (t.count_x == 0) & (pd.isna(t.ITERATION)): #to check
        print(f"Table is missing in ANCILLARY_RAW_MAX_TSTAMPS_INC_LOAD_TEST {t.table} --> {t.ITERATION}")
    elif (t.count_x == 0) & (t.ORIGINAL_DATASET == t.table) & (t.ITERATION > 1):
           print(f"Table is having zero count but it present iteration {t.table}")
    else:
        print(f"Table present in ANCILLARY_RAW_MAX_TSTAMPS_INC_LOAD_TEST {t.table}")
