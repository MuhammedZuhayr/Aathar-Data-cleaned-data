import pandas as pd
import os

print("Data Cleaning Process Started...\n")

# ----------------------------
# Ensure cleaned_data folder exists
# ----------------------------
os.makedirs("cleaned_data", exist_ok=True)

# ----------------------------
# STEP 2: CLEAN ALL RAW FILES
# ----------------------------

raw_files = [
    "raw_data/api_data_aadhar_biometric_0_500000.csv",
    "raw_data/api_data_aadhar_biometric_500000_1000000.csv",
    "raw_data/api_data_aadhar_biometric_1000000_1500000.csv",
    "raw_data/api_data_aadhar_biometric_1500000_1861108.csv"
]

cleaned_files = []

for idx, file in enumerate(raw_files, start=1):
    print(f"Processing file {idx}: {file}")

    df = pd.read_csv(file)

    # Remove rows with missing critical values
    df = df.dropna(subset=["date", "state", "district"])

    # Fill missing biometric values with 0
    df["bio_age_5_17"] = df["bio_age_5_17"].fillna(0)
    df["bio_age_17_"] = df["bio_age_17_"].fillna(0)

    cleaned_file = f"cleaned_data/cleaned_api_data_part{idx}.csv"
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

# Save final cleaned dataset
final_file = "cleaned_data/final_cleaned_api_data.csv"
df_all.to_csv(final_file, index=False)

print("\nFinal cleaned dataset saved successfully!")
print("File location:", final_file)
print("\nData Cleaning Process Completed Successfully ✅")

# ----------------------------
# STEP 4: DATA TYPE CORRECTION
# ----------------------------

print("\nStarting Step 4: Data Type Correction & Standardization...")

# Load final cleaned dataset
df = pd.read_csv("cleaned_data/final_cleaned_api_data.csv")

# Convert date column to datetime
df["date"] = pd.to_datetime(df["date"], errors="coerce")

# Remove rows where date conversion failed
df = df.dropna(subset=["date"])

# Standardize text columns
df["state"] = df["state"].str.strip().str.title()
df["district"] = df["district"].str.strip().str.title()

# Convert pincode and biometric columns to integers
df["pincode"] = df["pincode"].astype(int)
df["bio_age_5_17"] = df["bio_age_5_17"].astype(int)
df["bio_age_17_"] = df["bio_age_17_"].astype(int)

# Save final typed dataset
df.to_csv("cleaned_data/final_cleaned_api_data_typed.csv", index=False)

print("Step 4 completed: Data types corrected successfully!")
print("New file saved as: cleaned_data/final_cleaned_api_data_typed.csv")

# ----------------------------
# DATA VALIDATION
# ----------------------------

print("\nStarting Step 5: Data Validation & Quality Checks...")

df = pd.read_csv("cleaned_data/final_cleaned_api_data_typed.csv")

print("\nDataset Info:")
print(df.info())

print("\nMissing Values Check:")
print(df.isnull().sum())

print("\nChecking for negative values in biometric columns:")
print("bio_age_5_17 negatives:", (df["bio_age_5_17"] < 0).sum())
print("bio_age_17_ negatives:", (df["bio_age_17_"] < 0).sum())

print("\nDate Range:")
print("Start date:", df["date"].min())
print("End date:", df["date"].max())

print("\nSummary Statistics:")
print(df.describe())

print("\nStep 5 completed: Data validation successful ✅")

# ----------------------------
# STEP 5: HANDLE INCORRECT VALUES
# ----------------------------

print("\nRefining Step 5: Handling incorrect (0 / negative) values...")

df = pd.read_csv("cleaned_data/final_cleaned_api_data_typed.csv")

# Remove negative biometric values
df = df[(df["bio_age_5_17"] >= 0) & (df["bio_age_17_"] >= 0)]

# Remove zero values (treated as invalid / missing)
df = df[(df["bio_age_5_17"] != 0) & (df["bio_age_17_"] != 0)]

print("Incorrect values removed successfully.")

# ----------------------------
# STEP 6: CLEAN COLUMN NAMES
# ----------------------------

print("\nStarting Step 6: Cleaning column names...")

df.rename(columns={
    "bio_age_5_17": "bio_age_5_to_17",
    "bio_age_17_": "bio_age_above_17"
}, inplace=True)

print("Column names cleaned.")

# ----------------------------
# STEP 7: SAVE FINAL CLEAN DATASET
# ----------------------------

final_path = "cleaned_data/FINAL_MASTER_AADHAR_BIOMETRIC_DATA.csv"
df.to_csv(final_path, index=False)

print("\nStep 7 completed successfully!")
print(f"Final clean dataset saved at: {final_path}")
