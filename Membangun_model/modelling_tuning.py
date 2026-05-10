import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import RandomizedSearchCV
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix, classification_report
import mlflow
import dagshub
import os
import sys
import io
import warnings
warnings.filterwarnings('ignore')

# Memaksa output terminal Windows menggunakan UTF-8 agar tidak error saat DagsHub print emoji
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)


# -------------------------------------------------------------
# -------------------------------------------------------------
DAGSHUB_OWNER = 'mahezadaudabubakar' 
DAGSHUB_REPO = 'SML-Fraud-Detection'

dagshub.init(repo_owner=DAGSHUB_OWNER, repo_name=DAGSHUB_REPO, mlflow=True)

def load_data():
    print("Memuat dataset untuk pelatihan...")
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    train_path = os.path.join(base_dir, 'preprocessing', 'dataset_preprocessing', 'train.csv')
    test_path = os.path.join(base_dir, 'preprocessing', 'dataset_preprocessing', 'test.csv')
    
    train = pd.read_csv(train_path)
    test = pd.read_csv(test_path)
    
    X_train = train.drop('Class', axis=1)
    y_train = train['Class']
    X_test = test.drop('Class', axis=1)
    y_test = test['Class']
    
    return X_train, X_test, y_train, y_test

if __name__ == "__main__":
    X_train, X_test, y_train, y_test = load_data()
    
    mlflow.sklearn.autolog(disable=True)
    
    with mlflow.start_run(run_name="Tuned_RandomForest_Manual_Logging"):
        # Hyperparameter Tuning
        rf = RandomForestClassifier(random_state=42)
        param_grid = {
            'n_estimators': [50, 100],
            'max_depth': [10, 20, None]
        }
        
        print("Memulai Hyperparameter Tuning dengan RandomizedSearchCV...")
        search = RandomizedSearchCV(rf, param_distributions=param_grid, n_iter=2, cv=3, random_state=42, n_jobs=-1)
        search.fit(X_train, y_train)
        
        best_model = search.best_estimator_
        
        # 1. Manual Log parameter terbaik
        mlflow.log_params(search.best_params_)
        print(f"Best Parameters: {search.best_params_}")
        
        # Prediksi
        y_pred = best_model.predict(X_test)
        
        acc = accuracy_score(y_test, y_pred)
        prec = precision_score(y_test, y_pred)
        rec = recall_score(y_test, y_pred)
        f1 = f1_score(y_test, y_pred)
        
        # 2. Manual Log Metrics
        mlflow.log_metrics({
            "accuracy": acc,
            "precision": prec,
            "recall": rec,
            "f1_score": f1
        })
        print(f"Metrics - Acc: {acc:.4f}, Precision: {prec:.4f}, Recall: {rec:.4f}, F1: {f1:.4f}")
        
        # 3. Artefak Tambahan 1: Confusion Matrix Plot
        cm = confusion_matrix(y_test, y_pred)
        plt.figure(figsize=(6, 4))
        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues')
        plt.title('Confusion Matrix')
        plt.ylabel('True Label')
        plt.xlabel('Predicted Label')
        cm_path = "confusion_matrix.png"
        plt.savefig(cm_path)
        plt.close()
        
        # 4. Artefak Tambahan 2: Classification Report
        report = classification_report(y_test, y_pred)
        report_path = "classification_report.txt"
        with open(report_path, "w") as f:
            f.write(report)
            
        # Log Model dan Artefak ke MLflow/DagsHub
        mlflow.sklearn.log_model(best_model, "random_forest_model")
        mlflow.log_artifact(cm_path)
        mlflow.log_artifact(report_path)
        
        print("Model, Parameter, Metrik, dan Artefak berhasil di-log ke DagsHub!")
