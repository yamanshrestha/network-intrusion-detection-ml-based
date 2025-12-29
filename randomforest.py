import pandas as pd
import numpy as np
import os
import joblib
import logging
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score

# Define paths
TRAINFILES_PATH = r"E:\0UCM-MS Cyber Security\Artificial Intelligence\anti-gravity\trainfiles"
MODEL_DIR = r"E:\0UCM-MS Cyber Security\Artificial Intelligence\anti-gravity\model"
LOG_DIR = r"E:\0UCM-MS Cyber Security\Artificial Intelligence\anti-gravity\logs"
os.makedirs(MODEL_DIR, exist_ok=True)
os.makedirs(LOG_DIR, exist_ok=True)
MODEL_PATH = os.path.join(MODEL_DIR, "random_forest.pkl")
LOG_PATH = os.path.join(LOG_DIR, "randomforest.log")

# Setup Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_PATH),
        logging.StreamHandler()
    ]
)

def train_random_forest():
    logging.info("--- Random Forest Training & Cross Validation ---")
    
    clf = RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1)
    accuracies = []

def train_random_forest():
    logging.info("--- Random Forest Training (3-Fold) ---")
    
    # 3-Fold Training
    for i in range(1, 4):
        logging.info(f"\n--- Fold {i} ---")
        train_file = os.path.join(TRAINFILES_PATH, f"train_b{i}.csv")
        test_file = os.path.join(TRAINFILES_PATH, f"test_b{i}.csv")
        model_filename = f"randomforest-model{i}.pkl"
        model_save_path = os.path.join(MODEL_DIR, model_filename)
        
        try:
            logging.info(f"Loading training data: {train_file}")
            train_df = pd.read_csv(train_file)
            logging.info(f"Loading testing data: {test_file}")
            test_df = pd.read_csv(test_file)
            
            X_train = train_df.drop('Label', axis=1)
            y_train = train_df['Label']
            X_test = test_df.drop('Label', axis=1)
            y_test = test_df['Label']
            
            clf = RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1)
            logging.info(f"Training model {i}...")
            clf.fit(X_train, y_train)
            
            logging.info("Evaluating...")
            y_pred = clf.predict(X_test)
            acc = accuracy_score(y_test, y_pred)
            logging.info(f"Fold {i} Accuracy: {acc:.4f}")
            
            # Save model
            joblib.dump(clf, model_save_path)
            logging.info(f"Model saved to {model_save_path}")
            
        except FileNotFoundError:
            logging.error(f"Error: Data files for fold {i} not found.")
            return

if __name__ == "__main__":
    train_random_forest()
