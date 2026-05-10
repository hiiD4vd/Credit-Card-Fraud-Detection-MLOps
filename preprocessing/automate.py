import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from imblearn.over_sampling import SMOTE
import os

def load_data(file_path):
    print("Memuat dataset raw...")
    return pd.read_csv(file_path)

def preprocess_data(df):
    print("Melakukan preprocessing (drop kolom dan scaling)...")
    df = df.drop(['Time'], axis=1)
    
    scaler = StandardScaler()
    df['Amount'] = scaler.fit_transform(df['Amount'].values.reshape(-1, 1))
    
    X = df.drop('Class', axis=1)
    y = df['Class']
    
    print("Melakukan data splitting...")
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    return X_train, X_test, y_train, y_test

def handle_imbalanced(X_train, y_train):
    print("Menerapkan SMOTE pada data training...")
    smote = SMOTE(random_state=42)
    X_train_smote, y_train_smote = smote.fit_resample(X_train, y_train)
    return X_train_smote, y_train_smote

def save_data(X_train, y_train, X_test, y_test, output_dir):
    print(f"Menyimpan data siap latih ke folder {output_dir}...")
    os.makedirs(output_dir, exist_ok=True)
    
    train_df = pd.concat([pd.DataFrame(X_train), pd.Series(y_train, name='Class')], axis=1)
    test_df = pd.concat([pd.DataFrame(X_test), pd.Series(y_test, name='Class')], axis=1)
    
    train_df.to_csv(os.path.join(output_dir, 'train.csv'), index=False)
    test_df.to_csv(os.path.join(output_dir, 'test.csv'), index=False)
    print("Otomatisasi preprocessing Selesai!")

if __name__ == "__main__":
    RAW_DATA_PATH = '../dataset_raw/creditcard.csv'
    OUTPUT_DIR = 'dataset_preprocessing'
    
    # Pipeline eksekusi
    df = load_data(RAW_DATA_PATH)
    X_train, X_test, y_train, y_test = preprocess_data(df)
    X_train_sm, y_train_sm = handle_imbalanced(X_train, y_train)
    save_data(X_train_sm, y_train_sm, X_test, y_test, OUTPUT_DIR)
