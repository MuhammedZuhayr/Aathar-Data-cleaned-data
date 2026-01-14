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
    "raw_data/api_data_aadhar_demographic_0_500000.csv",
    "raw_data/api_data_aadhar_demographic_500000_1000000.csv",
    "raw_data/api_data_aadhar_demographic_1000000_1500000.csv",
    "raw_data/api_data_aadhar_demographic_1500000_2000000.csv",
    "raw_data/api_data_aadhar_demographic_2000000_2071700.csv"
]

cleaned_files = []

for idx, file in enumerate(raw_files, start=1):
    print(f"Processing file {idx}: {file}")

    df = pd.read_csv(file)

    # Remove rows with missing critical values
    df = df.dropna(subset=["date", "state", "district"])

    # Fill missing demographic values with 0
    df["demo_age_5_17"] = df["demo_age_5_17"].fillna(0)
    df["demo_age_17_"] = df["demo_age_17_"].fillna(0)

    cleaned_file = f"cleaned_data/cleaned_demographic_part{idx}.csv"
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

final_file = "cleaned_data/final_cleaned_demographic_data.csv"
df_all.to_csv(final_file, index=False)

print("\nFinal cleaned dataset saved successfully!")
print("File location:", final_file)

# ----------------------------
# STEP 4: DATA TYPE CORRECTION
# ----------------------------

print("\nStarting Step 4: Data Type Correction & Standardization...")

df = pd.read_csv(final_file)

# Convert date to datetime
df["date"] = pd.to_datetime(df["date"], errors="coerce")
df = df.dropna(subset=["date"])

# Standardize text columns
df["state"] = df["state"].str.strip().str.title()
df["district"] = df["district"].str.strip().str.title()

# Convert numeric columns
df["pincode"] = df["pincode"].astype(int)
df["demo_age_5_17"] = df["demo_age_5_17"].astype(int)
df["demo_age_17_"] = df["demo_age_17_"].astype(int)

typed_file = "cleaned_data/final_cleaned_demographic_data_typed.csv"
df.to_csv(typed_file, index=False)

print("Step 4 completed successfully!")
print(f"Typed file saved at: {typed_file}")

# ----------------------------
# STEP 5: DATA VALIDATION
# ----------------------------

print("\nStarting Step 5: Data Validation & Quality Checks...")

df = pd.read_csv(typed_file)

print("\nDataset Info:")
print(df.info())

print("\nMissing Values Check:")
print(df.isnull().sum())

print("\nNegative Value Check:")
print("demo_age_5_17 negatives:", (df["demo_age_5_17"] < 0).sum())
print("demo_age_17_ negatives:", (df["demo_age_17_"] < 0).sum())

print("\nDate Range:")
print("Start:", df["date"].min())
print("End:", df["date"].max())

print("\nSummary Statistics:")
print(df.describe())

print("\nStep 5 completed successfully ✅")

# ----------------------------
# STEP 6: HANDLE INCORRECT VALUES
# ----------------------------

print("\nHandling incorrect (0 / negative) values...")

df = df[
    (df["demo_age_5_17"] > 0) &
    (df["demo_age_17_"] > 0)
]

print("Incorrect values removed successfully.")

# ----------------------------
# STEP 7: CLEAN COLUMN NAMES
# ----------------------------

print("\nCleaning column names...")

df.rename(columns={
    "demo_age_5_17": "demographic_age_5_to_17",
    "demo_age_17_": "demographic_age_above_17"
}, inplace=True)

print("Column names cleaned.")

# ----------------------------
# STEP 8: SAVE FINAL MASTER DATASET
# ----------------------------

final_master = "cleaned_data/FINAL_MASTER_AADHAR_DEMOGRAPHIC_DATA.csv"
df.to_csv(final_master, index=False)

print("\nData Cleaning Process Completed Successfully ✅")
print(f"Final dataset saved at: {final_master}")
