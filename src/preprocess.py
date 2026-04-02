import pandas as pd
import re
import nltk
from nltk.corpus import stopwords
from sklearn.feature_extraction.text import TfidfVectorizer


try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')

stop_words = set(stopwords.words('english'))

def clean_text(text):
    if not isinstance(text, str):
        text = str(text)
    
    # 1. Linkləri analiz etmək üçün onları təmizləmədən əvvəl "işarələyirik"
    # preprocess.py daxilindəki shorteners hissəsini belə yenilə:
    shorteners = r"(bit\.ly|tinyurl\.com|cutt\.ly|t\.co|goo\.gl|ow\.ly)"
    if re.search(shorteners, text.lower()):
        text += " suspicious_link_detected " 
    
    # 2. Standart təmizləmə
    text = text.lower()
    text = re.sub(r'http\S+|www\S+|https\S+', '', text, flags=re.MULTILINE) 
    text = re.sub(r'[^a-zA-Z\s]', '', text)
    
    words = text.split()
    words = [w for w in words if w not in stop_words]
    return ' '.join(words)

def load_and_preprocess(filepath="data/emails.csv"):
    try:
        df = pd.read_csv(filepath)
        print(f"Dataset yükləndi: {len(df)} sətir")
        
        text_col = None
        for col in df.columns:
            if any(name in col.lower() for name in ['email', 'text', 'message']):
                text_col = col
                break
        
        if text_col:
            df['cleaned_text'] = df[text_col].apply(clean_text)
            print("Mətnlər və linklər analiz edildi.")
            return df
        else:
            print("Xəta: Text sütunu tapılmadı!")
            return None
            
    except Exception as e:
        print(f"Xəta baş verdi: {e}")
        return None

def create_vectorizer():
    return TfidfVectorizer(max_features=10000, ngram_range=(1, 2))