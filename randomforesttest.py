import pandas as pd
import os
import joblib
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
import json
import logging

# Define paths
TRAINFILES_PATH = r"E:\0UCM-MS Cyber Security\Artificial Intelligence\anti-gravity\trainfiles"
MODEL_DIR = r"E:\0UCM-MS Cyber Security\Artificial Intelligence\anti-gravity\model"
LOG_DIR = r"E:\0UCM-MS Cyber Security\Artificial Intelligence\anti-gravity\logs"
os.makedirs(LOG_DIR, exist_ok=True)
MODEL_PATH = os.path.join(MODEL_DIR, "random_forest.pkl")
MAPPING_PATH = os.path.join(TRAINFILES_PATH, "label_mapping.json")
LOG_PATH = os.path.join(LOG_DIR, "randomforesttest.log")

# Setup Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_PATH),
        logging.StreamHandler()
    ]
)

def test_random_forest():
    logging.info("--- Random Forest Testing ---")
    
    # Load Label Mapping
    if os.path.exists(MAPPING_PATH):
        with open(MAPPING_PATH, 'r') as f:
            mapping = json.load(f)
            # Convert keys to int, values are names
import pandas as pd
import os
import joblib
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
import json
import logging

# Define paths
TRAINFILES_PATH = r"E:\0UCM-MS Cyber Security\Artificial Intelligence\anti-gravity\trainfiles"
MODEL_DIR = r"E:\0UCM-MS Cyber Security\Artificial Intelligence\anti-gravity\model"
LOG_DIR = r"E:\0UCM-MS Cyber Security\Artificial Intelligence\anti-gravity\logs"
os.makedirs(LOG_DIR, exist_ok=True)
MODEL_PATH = os.path.join(MODEL_DIR, "random_forest.pkl")
LABEL_MAPPING_PATH = os.path.join(TRAINFILES_PATH, "label_mapping.json")
LOG_PATH = os.path.join(LOG_DIR, "randomforesttest.log")

# Setup Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_PATH),
        logging.StreamHandler()
    ]
)

def test_random_forest():
    logging.info("--- Random Forest Testing (3-Fold) ---")
    
    # Load Label Mapping
    try:
        with open(LABEL_MAPPING_PATH, 'r') as f:
            label_mapping = json.load(f)
            # Convert keys to int
            label_mapping = {int(k): v for k, v in label_mapping.items()}
        logging.info("Label mapping loaded.")
    except FileNotFoundError:
        logging.error("Label mapping file not found.")
        return

    for i in range(1, 4):
        logging.info(f"\n--- Testing Fold {i} ---")
        model_filename = f"randomforest-model{i}.pkl"
        model_path = os.path.join(MODEL_DIR, model_filename)
        test_file = os.path.join(TRAINFILES_PATH, f"test_b{i}.csv")
        
        if not os.path.exists(model_path):
            logging.error(f"Model file {model_filename} not found.")
            continue
            
        if not os.path.exists(test_file):
            logging.error(f"Test file {test_file} not found.")
            continue

        # Load Model
        logging.info(f"Loading model: {model_filename}")
        clf = joblib.load(model_path)
        
        # Load Test Data
        logging.info(f"Loading test data: {test_file}")
        test_df = pd.read_csv(test_file)
        X_test = test_df.drop('Label', axis=1)
        y_test = test_df['Label']
        
        # Predict
        logging.info("Predicting...")
        y_pred = clf.predict(X_test)
        
        # Save Results
        result_df = test_df.copy()
        result_df['Predicted_Label'] = y_pred
        # Optional: Add predicted label name if mapping exists
        if label_mapping:
             result_df['Predicted_Label_Name'] = result_df['Predicted_Label'].map(label_mapping)
        
        result_filename = f"result_test_b{i}_randomforest.csv"
        result_path = os.path.join(TRAINFILES_PATH, result_filename)
        result_df.to_csv(result_path, index=False)
        logging.info(f"Results saved to {result_path}")
        
        # Metrics
        acc = accuracy_score(y_test, y_pred)
        logging.info(f"Fold {i} Accuracy: {acc:.4f}")
        
        print(f"\nFold {i} Classification Report:")
        report = classification_report(y_test, y_pred, target_names=[label_mapping[i] for i in sorted(label_mapping.keys()) if i in set(y_test) | set(y_pred)])
        print(report)
        logging.info(f"Fold {i} Classification Report:\n{report}")
        
        # Confusion Matrix
        cm = confusion_matrix(y_test, y_pred)
        plt.figure(figsize=(12, 10))
        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', 
                    xticklabels=[label_mapping[i] for i in sorted(label_mapping.keys()) if i in set(y_test) | set(y_pred)],
                    yticklabels=[label_mapping[i] for i in sorted(label_mapping.keys()) if i in set(y_test) | set(y_pred)])
        plt.title(f'Confusion Matrix - Random Forest Fold {i}')
        plt.ylabel('True Label')
        plt.xlabel('Predicted Label')
        plt.tight_layout()
        cm_path = os.path.join(TRAINFILES_PATH, f"random_forest_fold{i}_cm.png")
        plt.savefig(cm_path)
        logging.info(f"Confusion Matrix plot saved to {cm_path}")
        plt.close()

if __name__ == "__main__":
    test_random_forest()
