import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import joblib
import pandas as pd

from src.preprocess import load_and_preprocess, create_vectorizer
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from src.preprocess import load_and_preprocess, create_vectorizer

def train_model():
    df = load_and_preprocess()
    if df is None:
        print("Dataset tapilmadi. Once data/emails.csv fayli yaradin!")
        return None
    
    text_col = 'cleaned_text'
    label_col = None
    for col in df.columns:
        if 'label' in col.lower() or 'class' in col.lower() or 'type' in col.lower():
            label_col = col
            break
    
    if label_col is None:
        print("Label sutunu tapilmadi! CSV-de 'label' ve ya 'class' sutunu olmalidir")
        return None
    
    vectorizer = create_vectorizer()
    X = vectorizer.fit_transform(df[text_col])
    y = df[label_col]
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    print("Model oyredilir...")
    model = RandomForestClassifier(
    n_estimators=200, 
    class_weight='balanced', 
    random_state=42
)
    model.fit(X_train, y_train)
    
    y_pred = model.predict(X_test)
    cm = confusion_matrix(y_test, y_pred)
    print("Confusion Matrix:")
    print(cm)
    accuracy = accuracy_score(y_test, y_pred)
    
    print(f"\n✅ Model oyredildi!")
    print(f"📊 Test deqiqliyi: {accuracy:.4f}")
    print("\n📋 Classification Report:")
    print(classification_report(y_test, y_pred))
    
    joblib.dump(model, 'models/phishing_model.pkl')
    joblib.dump(vectorizer, 'models/vectorizer.pkl')
    print("\n💾 Model saxlanildi: models/phishing_model.pkl")
    
    return model