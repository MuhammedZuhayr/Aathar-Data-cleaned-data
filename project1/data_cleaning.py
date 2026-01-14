import pandas as pd
import os

print("Data Cleaning Process Started...\n")

# ----------------------------
# Ensure cleaned_data folder exists
# ----------------------------
os.makedirs("cleaned_data", exist_ok=True)

# ----------------------------
# STEP 1 & 2: CLEAN ALL RAW FILES
# ----------------------------

raw_files = [
    "raw_data/api_data_aadhar_enrolment_0_500000.csv",
    "raw_data/api_data_aadhar_enrolment_500000_1000000.csv",
    "raw_data/api_data_aadhar_enrolment_1000000_1006029.csv"
]

cleaned_files = []

for idx, file in enumerate(raw_files, start=1):
    print(f"Processing file {idx}: {file}")

    df = pd.read_csv(file)

    # Standardize column names early
    df.columns = df.columns.str.strip().str.lower()

    # Drop rows with missing critical identifiers
    critical_cols = [c for c in ["date", "state", "district"] if c in df.columns]
    df = df.dropna(subset=critical_cols)

    # Fill numeric columns safely
    numeric_cols = df.select_dtypes(include=["int64", "float64"]).columns
    for col in numeric_cols:
        df[col] = df[col].fillna(0)

    cleaned_file = f"cleaned_data/cleaned_enrolment_part{idx}.csv"
    df.to_csv(cleaned_file, index=False)

    cleaned_files.append(cleaned_file)
    print(f"Saved cleaned file: {cleaned_file}\n")

# ----------------------------
# STEP 3: MERGE & REMOVE DUPLICATES
# ----------------------------

print("Merging cleaned files and removing duplicates...")

df_all = pd.concat(
    [pd.read_csv(file) for file in cleaned_files],
    ignore_index=True
)

print("Combined dataset shape (before duplicates removal):", df_all.shape)

duplicate_count = df_all.duplicated().sum()
print("Duplicate rows found:", duplicate_count)

df_all = df_all.drop_duplicates()

print("Dataset shape (after duplicates removal):", df_all.shape)

merged_file = "cleaned_data/final_cleaned_enrolment_data.csv"
df_all.to_csv(merged_file, index=False)

print("\nFinal cleaned dataset saved successfully!")
print("File location:", merged_file)

# ----------------------------
# STEP 4: DATA TYPE CORRECTION
# ----------------------------

print("\nStarting Step 4: Data Type Correction...")

df = pd.read_csv(merged_file)

# Date correction
if "date" in df.columns:
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.dropna(subset=["date"])

# Standardize text columns
for col in ["state", "district", "sub_district"]:
    if col in df.columns:
        df[col] = df[col].astype(str).str.strip().str.title()

# Convert numeric columns
numeric_cols = df.select_dtypes(include=["int64", "float64"]).columns
for col in numeric_cols:
    df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0).astype(int)

typed_file = "cleaned_data/final_cleaned_enrolment_data_typed.csv"
df.to_csv(typed_file, index=False)

print("Step 4 completed successfully!")

# ----------------------------
# STEP 5: DATA VALIDATION
# ----------------------------

print("\nStarting Step 5: Data Validation...")

print("\nDataset Info:")
print(df.info())

print("\nMissing Values Check:")
print(df.isnull().sum())

print("\nNegative value check:")
for col in numeric_cols:
    print(col, "negatives:", (df[col] < 0).sum())

if "date" in df.columns:
    print("\nDate Range:")
    print("Start:", df["date"].min())
    print("End:", df["date"].max())

print("\nSummary Statistics:")
print(df.describe())

print("\nStep 5 completed successfully ✅")

# ----------------------------
# STEP 6: HANDLE INCORRECT VALUES
# ----------------------------

print("\nHandling incorrect values...")

for col in numeric_cols:
    df = df[df[col] >= 0]

print("Incorrect values removed.")

# ----------------------------
# STEP 7: CLEAN COLUMN NAMES
# ----------------------------

print("\nCleaning column names...")

df.columns = (
    df.columns
    .str.lower()
    .str.strip()
    .str.replace(" ", "_")
)

# ----------------------------
# STEP 8: SAVE FINAL MASTER DATASET
# ----------------------------

final_path = "cleaned_data/FINAL_MASTER_AADHAR_ENROLMENT_DATA.csv"
df.to_csv(final_path, index=False)

print("\nData Cleaning Process Completed Successfully ✅")
print("Final dataset saved at:", final_path)
