import nbformat as nbf

nb = nbf.v4.new_notebook()

cells = [
    nbf.v4.new_markdown_cell("# Eksperimen Proyek MLOps\n**Credit Card Fraud Detection**"),
    
    nbf.v4.new_code_cell("""import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from imblearn.over_sampling import SMOTE
import os
import warnings
warnings.filterwarnings('ignore')"""),
    
    nbf.v4.new_markdown_cell("## 1. Data Loading"),
    
    nbf.v4.new_code_cell("""
df = pd.read_csv('../dataset_raw/creditcard.csv')
display(df.head())"""),
    
    nbf.v4.new_markdown_cell("## 2. Exploratory Data Analysis (EDA)"),
    
    nbf.v4.new_code_cell("""# Cek informasi dataset dan missing values
display(df.info())
print(f"Missing values: {df.isnull().sum().max()}")

plt.figure(figsize=(6, 4))
sns.countplot(x='Class', data=df)
plt.title('Distribusi Kelas (0: Normal, 1: Fraud)')
plt.show()"""),
    
    nbf.v4.new_markdown_cell("## 3. Data Preprocessing"),
    
    nbf.v4.new_code_cell("""
df = df.drop(['Time'], axis=1)

scaler = StandardScaler()
df['Amount'] = scaler.fit_transform(df['Amount'].values.reshape(-1, 1))

# Splitting Data
X = df.drop('Class', axis=1)
y = df['Class']

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
print(f"X_train shape: {X_train.shape}, y_train shape: {y_train.shape}")"""),
    
    nbf.v4.new_markdown_cell("## 4. Handle Imbalanced Data (SMOTE)"),
    
    nbf.v4.new_code_cell("""
smote = SMOTE(random_state=42)
X_train_smote, y_train_smote = smote.fit_resample(X_train, y_train)

print(f"Distribusi Kelas Training sebelum SMOTE:\\n{y_train.value_counts()}\\n")
print(f"Distribusi Kelas Training setelah SMOTE:\\n{y_train_smote.value_counts()}")"""),
    
    nbf.v4.new_markdown_cell("## 5. Menyimpan Data"),
    
    nbf.v4.new_code_cell("""# Menggabungkan kembali X dan y
train_df = pd.concat([pd.DataFrame(X_train_smote, columns=X.columns), pd.Series(y_train_smote, name='Class')], axis=1)
test_df = pd.concat([pd.DataFrame(X_test, columns=X.columns), pd.Series(y_test, name='Class')], axis=1)

os.makedirs('dataset_preprocessing', exist_ok=True)
train_df.to_csv('dataset_preprocessing/train.csv', index=False)
test_df.to_csv('dataset_preprocessing/test.csv', index=False)
print("Data sukses disimpan ke preprocessing/dataset_preprocessing/")""")
]

nb['cells'] = cells

with open('preprocessing/Eksperimen_Proyek.ipynb', 'w') as f:
    nbf.write(nb, f)
print("Notebook Eksperimen_Proyek.ipynb berhasil dibuat.")
