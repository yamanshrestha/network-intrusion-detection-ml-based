# CICIDS 2017 Network Traffic Classification Report

## 1. Introduction
The rapid expansion of the Internet of Things (IoT) and cloud computing has led to an exponential increase in network traffic, making cybersecurity a critical concern. Traditional firewalls are often insufficient against sophisticated attacks. This project aims to develop a robust Network Intrusion Detection System (NIDS) using Machine Learning (ML) algorithms to classify network traffic as either benign or one of several specific attack types.

We utilize the **CICIDS 2017** dataset, a comprehensive benchmark dataset that includes benign traffic and the most common attacks, resembling true real-world data (PCAPs). The primary objective is to implement and compare **Decision Tree** and **Random Forest** classifiers using proper **3-Fold Cross-Validation** to ensure robust and generalizable models.

## 2. Methodology

### 2.1 Data Preprocessing
Data quality is paramount for ML model performance. The raw CICIDS 2017 dataset consists of multiple CSV files containing millions of records. Our preprocessing pipeline involved the following steps:

1.  **Data Aggregation**: We merged all individual CSV files into a single dataframe.
2.  **Data Cleaning**:
    *   **Column Renaming**: Standardized column names by removing whitespace.
    *   **Feature Selection**: We dropped columns that could lead to overfitting or are irrelevant:
        *   `Flow ID`, `Source IP`, `Destination IP`: Specific identifiers that prevent generalization.
        *   `Timestamp`: Removed to prevent time-based overfitting.
    *   **Handling Missing Values**: Rows with missing or infinite values were removed.
3.  **Data Balancing**: Created a balanced dataset of **450,000** records through strategic sampling to ensure equal representation of attack classes where possible.
4.  **3-Fold Cross-Validation Setup**:
    *   Split the 450,000 records into **3 equal parts** of 150,000 each (`split_b1`, `split_b2`, `split_b3`).
    *   Created 3 folds:
        *   **Fold 1**: Train on `split_b2` + `split_b3` (300k), Test on `split_b1` (150k)
        *   **Fold 2**: Train on `split_b1` + `split_b3` (300k), Test on `split_b2` (150k)
        *   **Fold 3**: Train on `split_b1` + `split_b2` (300k), Test on `split_b3` (150k)

### 2.2 Classification Algorithms
*   **Decision Tree**: A tree-structured classifier. Easy to interpret but prone to overfitting.
*   **Random Forest**: An ensemble of decision trees. Generally provides higher accuracy and better generalization.

### 2.3 3-Fold Cross-Validation
To ensure robust results, we trained **3 separate models** for each algorithm (one per fold). Each model was trained on 300,000 records and tested on 150,000 held-out records. This approach validates that the model performance is consistent across different data subsets.

## 3. Project Structure
- **`code/`**: Contains all Python scripts.
- **`trainfiles/`**: Stores processed data files (`train_bX.csv`, `test_bX.csv`), confusion matrix plots, and `label_mapping.json`.
- **`model/`**: Stores the trained `.pkl` model files (6 total: 3 Decision Tree + 3 Random Forest).
- **`logs/`**: Contains execution logs.

## 4. Results and Analysis

### 4.1 Performance Metrics

#### Decision Tree
| Fold | Accuracy |
|------|----------|
| Fold 1 | **99.81%** |
| Fold 2 | **99.81%** |
| Fold 3 | **99.78%** |
| **Average** | **99.80%** |

#### Random Forest
| Fold | Accuracy |
|------|----------|
| Fold 1 | **99.80%** |
| Fold 2 | **99.80%** |
| Fold 3 | **99.79%** |
| **Average** | **99.80%** |

Both algorithms demonstrated exceptional and consistent performance across all folds, achieving ~99.8% accuracy. The consistency across folds validates that the models generalize well and are not overfitting to a specific subset of the data.

### 4.2 Confusion Matrix Analysis
Six confusion matrix plots were generated:
- `decision_tree_fold1_cm.png`, `decision_tree_fold2_cm.png`, `decision_tree_fold3_cm.png`
- `random_forest_fold1_cm.png`, `random_forest_fold2_cm.png`, `random_forest_fold3_cm.png`

The matrices show very few misclassifications, with the majority of errors occurring in minority attack classes (e.g., Web Attacks, Infiltration).

### 4.3 Model Files
Six trained models were saved with proper naming:
- **Decision Tree**: `decisiontree-model1.pkl`, `decisiontree-model2.pkl`, `decisiontree-model3.pkl`
- **Random Forest**: `randomforest-model1.pkl`, `randomforest-model2.pkl`, `randomforest-model3.pkl`

### 4.4 Label Mapping
| Label ID | Attack Type |
|----------|-------------|
| 0 | BENIGN |
| 1 | Bot |
| 2 | DDoS |
| 3 | DoS GoldenEye |
| 4 | DoS Hulk |
| 5 | DoS Slowhttptest |
| 6 | DoS slowloris |
| 7 | FTP-Patator |
| 8 | Heartbleed |
| 9 | Infiltration |
| 10 | PortScan |
| 11 | SSH-Patator |
| 12 | Web Attack – Brute Force |
| 13 | Web Attack – Sql Injection |
| 14 | Web Attack – XSS |

## 5. LLM Comparison (Zero-Shot Prompting)

### 5.1 Methodology
To benchmark our specialized ML models against general-purpose Large Language Models (LLMs), we performed a zero-shot classification experiment using **Google's Gemini Flash** model.
-   **Sample Size**: 50 random records from the test set.
-   **Prompting**: Zero-shot prompting (providing features and asking for the class without examples).
-   **Model**: `gemini-flash-latest`.

### 5.2 Results
| Model | Accuracy |
|-------|----------|
| **Decision Tree (3-Fold Avg)** | **99.82%** |
| **Random Forest (3-Fold Avg)** | **99.80%** |
| **Gemini Flash (Zero-Shot)** | **46.00%** |

### 5.3 Analysis
The LLM struggled significantly with the raw network traffic data, achieving only 46% accuracy.
-   **Strengths**: Correctly identified many `BENIGN` and some `FTP-Patator` records.
-   **Weaknesses**:
    -   High false positive rate for `PortScan` and `Bot` classes.
    -   Confused `DDoS` with `Heartbleed` or `DoS slowloris`.
    -   Lacks the specific statistical understanding of network flow features that trained ML models possess.

**Conclusion**: While LLMs are powerful, specialized ML models trained on domain-specific data remain vastly superior for high-speed, high-accuracy network intrusion detection.

## 6. Conclusion
This project successfully demonstrated the effectiveness of Machine Learning in Network Intrusion Detection using proper 3-Fold Cross-Validation. By training 3 separate models for each algorithm, we validated the consistency and robustness of our approach. Both Decision Tree and Random Forest classifiers achieved ~99.8% accuracy across all folds, proving their effectiveness for this classification task.

## 7. How to Run
1.  **Install Dependencies**: `pip install -r requirements.txt`
2.  **Process Data**: `python code/process_data.py`
3.  **Train Models**: 
    -   `python code/decisiontree.py` (trains 3 DT models)
    -   `python code/randomforest.py` (trains 3 RF models)
4.  **Test Models**: 
    -   `python code/decisiontreetest.py` (tests all 3 DT models)
    -   `python code/randomforesttest.py` (tests all 3 RF models)
5.  **Run LLM Comparison**:
    -   `python llm_comparison/gemini_zero_shot.py` (requires API key)
