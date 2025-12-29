import pandas as pd
import numpy as np
import glob
import os
import json
from sklearn.preprocessing import LabelEncoder

# Define paths
DATASET_PATH = r"E:\0UCM-MS Cyber Security\Artificial Intelligence\anti-gravity\dataset"
OUTPUT_PATH = r"E:\0UCM-MS Cyber Security\Artificial Intelligence\anti-gravity\trainfiles"

def process_data():
    print("Loading dataset files...")
    all_files = glob.glob(os.path.join(DATASET_PATH, "*.csv"))
    
    if not all_files:
        print(f"No CSV files found in {DATASET_PATH}")
        return

    df_list = []
    for filename in all_files:
        print(f"Reading {os.path.basename(filename)}...")
        try:
            df = pd.read_csv(filename, encoding='cp1252', low_memory=False)
            df.columns = df.columns.str.strip()
            df_list.append(df)
        except Exception as e:
            print(f"Error reading {filename}: {e}")

    if not df_list:
        print("No data loaded.")
        return

    print("Concatenating dataframes...")
    full_df = pd.concat(df_list, ignore_index=True)
    
    # Drop non-numeric columns
    cols_to_drop = ['Flow ID', 'Source IP', 'Destination IP', 'Timestamp']
    print(f"Dropping columns: {cols_to_drop}")
    full_df.drop(columns=cols_to_drop, errors='ignore', inplace=True)

    # Handle missing and infinite values
    print("Handling missing and infinite values...")
    full_df.replace([np.inf, -np.inf], np.nan, inplace=True)
    full_df.dropna(inplace=True)
    
    # Encode labels
    print("Encoding labels...")
    le = LabelEncoder()
    full_df['Label'] = le.fit_transform(full_df['Label'])
    
    # Save label mapping
    label_mapping = dict(zip(le.classes_, le.transform(le.classes_)))
    print("Label mapping:", label_mapping)

    # Balance and Sample Data
    target_total = 450000
    print(f"Sampling {target_total} balanced records...")
    
    unique_labels = full_df['Label'].unique()
    n_classes = len(unique_labels)
    samples_per_class = target_total // n_classes
    
    sampled_dfs = []
    remaining_needed = target_total
    
    for label in unique_labels:
        class_subset = full_df[full_df['Label'] == label]
        n_available = len(class_subset)
        
        if n_available >= samples_per_class:
            sampled_dfs.append(class_subset.sample(n=samples_per_class, random_state=42))
            remaining_needed -= samples_per_class
        else:
            sampled_dfs.append(class_subset)
            remaining_needed -= n_available
            
    balanced_df = pd.concat(sampled_dfs)
    
    # Second pass: fill if needed
    current_count = len(balanced_df)
    if current_count < target_total:
        needed = target_total - current_count
        print(f"Need {needed} more samples to reach {target_total}...")
        remaining_df = full_df.drop(balanced_df.index)
        
        if len(remaining_df) >= needed:
            extra_samples = remaining_df.sample(n=needed, random_state=42)
            balanced_df = pd.concat([balanced_df, extra_samples], ignore_index=True)
        else:
            print(f"Warning: Not enough data to reach {target_total}.")
            balanced_df = full_df

    # Shuffle the final dataset
    balanced_df = balanced_df.sample(frac=1, random_state=42).reset_index(drop=True)
    print(f"Final dataset shape: {balanced_df.shape}")
    
    # Create output directory
    os.makedirs(OUTPUT_PATH, exist_ok=True)
    
    # Save label mapping
    label_mapping_dict = {str(v): k for k, v in label_mapping.items()}
    with open(os.path.join(OUTPUT_PATH, "label_mapping.json"), 'w') as f:
        json.dump(label_mapping_dict, f, indent=2)
    print("Label mapping saved.")
    
    # Split into 3 equal parts (150k each)
    print("Splitting into 3 equal parts...")
    split_size = len(balanced_df) // 3
    split_b1 = balanced_df.iloc[:split_size]
    split_b2 = balanced_df.iloc[split_size:2*split_size]
    split_b3 = balanced_df.iloc[2*split_size:]
    
    print(f"Split sizes: B1={len(split_b1)}, B2={len(split_b2)}, B3={len(split_b3)}")
    
    # Save split files
    print("Saving split files...")
    split_b1.to_csv(os.path.join(OUTPUT_PATH, "splitb1.csv"), index=False)
    split_b2.to_csv(os.path.join(OUTPUT_PATH, "splitb2.csv"), index=False)
    split_b3.to_csv(os.path.join(OUTPUT_PATH, "splitb3.csv"), index=False)
    
    # Create Train/Test Batches for 3-Fold CV
    # Fold 1: Test on B1, Train on B2+B3
    print("Creating Fold 1 files...")
    test_b1 = split_b1
    train_b1 = pd.concat([split_b2, split_b3])
    train_b1.to_csv(os.path.join(OUTPUT_PATH, "train_b1.csv"), index=False)
    test_b1.to_csv(os.path.join(OUTPUT_PATH, "test_b1.csv"), index=False)
    
    # Fold 2: Test on B2, Train on B1+B3
    print("Creating Fold 2 files...")
    test_b2 = split_b2
    train_b2 = pd.concat([split_b1, split_b3])
    train_b2.to_csv(os.path.join(OUTPUT_PATH, "train_b2.csv"), index=False)
    test_b2.to_csv(os.path.join(OUTPUT_PATH, "test_b2.csv"), index=False)
    
    # Fold 3: Test on B3, Train on B1+B2
    print("Creating Fold 3 files...")
    test_b3 = split_b3
    train_b3 = pd.concat([split_b1, split_b2])
    train_b3.to_csv(os.path.join(OUTPUT_PATH, "train_b3.csv"), index=False)
    test_b3.to_csv(os.path.join(OUTPUT_PATH, "test_b3.csv"), index=False)

    print("Data processing complete. Files saved to:", OUTPUT_PATH)
    print("\nGenerated files:")
    print("  - splitb1.csv, splitb2.csv, splitb3.csv")
    print("  - train_b1.csv, train_b2.csv, train_b3.csv")
    print("  - test_b1.csv, test_b2.csv, test_b3.csv")
    print("  - label_mapping.json")

if __name__ == "__main__":
    process_data()
