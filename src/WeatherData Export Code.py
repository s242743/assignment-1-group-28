import pandas as pd

# --- assume df is loaded; if not, read it:
csv_file = r"C:\Users\Axel\OneDrive - Danmarks Tekniske Universitet\Dokumenter\DTU\Machine Learning\Energydata export 2020-2025.csv"

df = pd.read_csv(csv_file)

time_col  = df.columns[0]
data_cols = df.columns[1:]

# Ensure datetime + sort and coerce non-numerics to NaN
df[time_col] = pd.to_datetime(df[time_col], errors="coerce")
df = df.sort_values(time_col).reset_index(drop=True)
# for c in data_cols:
#     df[c] = pd.to_numeric(df[c], errors="coerce")  # turns 'Unknown'/'-' etc. into NaN

# Row-level NaN mask: True if any column is NaN at that timestamp
row_has_nan = df[data_cols].isna().any(axis=1)

# Compute run lengths of consecutive True in row_has_nan
grp = (row_has_nan != row_has_nan.shift(fill_value=False)).cumsum()
run_len = row_has_nan.groupby(grp).transform("size").where(row_has_nan, 0)

# Drop rows that belong to runs > 1
drop_mask = run_len > 1
rows_before = len(df)
df = df.loc[~drop_mask].copy()
rows_dropped = rows_before - len(df)

# Interpolate remaining single-row NaNs (inside only; no edge extrapolation)
missing_before = int(df[data_cols].isna().sum().sum())
df = df.set_index(time_col)
df[data_cols] = df[data_cols].interpolate(method="time", limit_area="inside", limit_direction="both")
df = df.reset_index()
missing_after = int(df[data_cols].isna().sum().sum())

print(f"Dropped rows (runs >1 with any NaN): {rows_dropped}")
print(f"Interpolated single-row gaps (cells filled): {missing_before - missing_after}")
if missing_after:
    print(f"Remaining NaNs after interpolation: {missing_after} (likely at edges).")

# --- Export to CSV --- 
output_path = r"C:\Users\Axel\OneDrive - Danmarks Tekniske Universitet\Dokumenter\cleaned_energydata_2020_2025.csv"
df.to_csv( output_path, index=False, date_format="%Y-%m-%d %H:%M:%S", # nice readable timestamps 
          float_format="%.3f" # optional: round numbers 
          ) 
print(f"Saved to {output_path}")