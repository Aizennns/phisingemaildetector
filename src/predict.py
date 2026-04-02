import joblib
import re
from difflib import SequenceMatcher
from src.preprocess import clean_text

def load_model_and_vectorizer():
    try:
        model = joblib.load('models/phishing_model.pkl')
        vectorizer = joblib.load('models/vectorizer.pkl')
        return model, vectorizer
    except:
        return None, None

def check_typosquatting(text_low):
    """Link rəsmi domenlərə təhlükəli dərəcədə bənzəyirmi?"""
    official_list = ["e-gov.az", "unec.edu.az", "google.com", "microsoft.com", "instagram.com", "facebook.com"]
    
    # Mətndəki domenləri tapırıq
    found_domains = re.findall(r'https?://(?:www\.)?([^/\s]+)', text_low)
    
    for domain in found_domains:
        if domain in official_list:
            continue
            
        for official in official_list:
            # Oxşarlıq nisbətini ölçürük
            similarity = SequenceMatcher(None, domain, official).ratio()
            
            # Əgər 80% və 99% arası bənzəyirsə (tam eyni deyil, amma çox oxşardır)
            if 0.8 <= similarity < 1.0:
                return True, official, domain
    return False, None, None

def check_heuristics(text):
    text_low = text.lower()
    
    # 1. ŞÜBHƏLİ LİNK DETEKTORU (Qısaldılmış linklər)
    shorteners = r"(bit\.ly|tinyurl\.com|cutt\.ly|t\.co|goo\.gl|ow\.ly|is\.gd)"
    is_suspicious_link = bool(re.search(shorteners, text_low))
    
    has_any_link = 'http' in text_low or 'www.' in text_low
    
    # 2. ŞÜBHƏLİ SÖZLƏR
    danger_words = ['kart', 'kod', 'parol', 'şifrə', 'təcili', 'dərhal', 'verify', 'payment', 'ödəniş']
    danger_count = sum(1 for word in danger_words if word in text_low)
    
    return is_suspicious_link, has_any_link, danger_count

def predict_email(email_text):
    model, vectorizer = load_model_and_vectorizer()
    if model is None: return "Model xətası!"
    
    text_low = email_text.lower()
    is_suspicious_link, has_any_link, danger_count = check_heuristics(email_text)
    
    # TYPOSQUATTING YOXLAMASI 
    is_fake, target, fake_domain = check_typosquatting(text_low)
    if is_fake:
        return f"🚨 SAXTA LİNK! ('{fake_domain}' linki '{target}' saytına oxşamağa çalışır)"

    # ÜBHƏLİ LİNK
    if is_suspicious_link:
        return f"🚨 PHISHING EMAIL! (Şübhəli qısaldılmış link: 0.99)"

    #RƏSMİ DOMEN YOXLAMASI
    safe_domains = [".gov.az", ".edu.az", "e-gov.az", "unec.edu.az", "google.com", "microsoft.com"]
    is_official = any(domain in text_low for domain in safe_domains)

    if is_official and danger_count == 0:
        return f"✅ TƏHLÜKƏSİZ (Rəsmi mənbə. Güvənlik: 99.9%)"

    # Aİ ANALİZİ
    cleaned = clean_text(email_text)
    vectorized = vectorizer.transform([cleaned])
    probs = model.predict_proba(vectorized)[0]
    base_prob = probs[1] if len(probs) > 1 else probs[0]

    if not has_any_link and danger_count >= 2:
        final_score = max(base_prob, 0.75)
    elif not has_any_link and danger_count == 0:
        final_score = min(base_prob, 0.20)
    elif is_official and danger_count > 0:
        final_score = max(base_prob, 0.50)
    else:
        final_score = base_prob

    if final_score >= 0.50:
        return f"🚨 PHISHING EMAIL! (Ehtimal: {final_score:.2f})"
    else:
        return f"✅ TƏHLÜKƏSİZ (Güvənlik: {(1.0 - final_score)*100:.1f}%)"