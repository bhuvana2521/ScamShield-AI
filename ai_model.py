import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split

# -------------------------
# Load dataset
# -------------------------
data = pd.read_csv("dataset.csv")

# Detect dataset columns
text_col = None
label_col = None

for col in data.columns:
    if col.lower() in ["text", "message", "sms", "content"]:
        text_col = col
    if col.lower() in ["label", "category", "type"]:
        label_col = col

# Fallback if not detected
if text_col is None:
    text_col = data.columns[0]

if label_col is None:
    label_col = data.columns[1]

X = data[text_col]
y = data[label_col]

print(f"Dataset loaded: {len(data)} samples")
print(f"   Scam: {sum(y == 'scam')}, Safe: {sum(y == 'safe')}")

# -------------------------
# Train AI Model with better parameters
# -------------------------
vectorizer = TfidfVectorizer(
    max_features=1000,
    ngram_range=(1, 2),  # Use both single words and pairs
    min_df=1,
    max_df=0.9
)

X_vec = vectorizer.fit_transform(X)

# Use balanced class weights to handle any imbalance
model = LogisticRegression(
    class_weight='balanced',
    max_iter=1000,
    random_state=42
)

model.fit(X_vec, y)

# Identify scam class index
classes = list(model.classes_)
print(f"   Classes: {classes}")

# Find the index for scam probability
if "scam" in classes:
    scam_index = classes.index("scam")
else:
    scam_index = 1

# Test the model
test_safe = "Hi mom, how are you?"
test_scam = "URGENT! Verify your bank account now!"

vec_safe = vectorizer.transform([test_safe])
vec_scam = vectorizer.transform([test_scam])

pred_safe = model.predict(vec_safe)[0]
pred_scam = model.predict(vec_scam)[0]

prob_safe = model.predict_proba(vec_safe)[0][scam_index]
prob_scam = model.predict_proba(vec_scam)[0][scam_index]

print(f"   Test safe message: {pred_safe} (scam prob: {prob_safe:.2%})")
print(f"   Test scam message: {pred_scam} (scam prob: {prob_scam:.2%})")
print("Model trained successfully!")


# -------------------------
# Scam Detection Function
# -------------------------
def detect_scam(message):
    """
    Detect if a message is a scam or safe
    
    Returns:
        prediction: 'scam' or 'safe'
        probability: probability of being a scam (0.0 to 1.0)
    """
    vec = vectorizer.transform([message])
    
    prediction = model.predict(vec)[0]
    
    # Get probability of scam class
    probability = model.predict_proba(vec)[0][scam_index]
    
    return prediction, probability


# -------------------------
# Explainable AI
# -------------------------
def explain_prediction(message, risk_score):

    message = message.lower()

    suspicious_keywords = [
        "urgent",
        "verify",
        "login",
        "bank",
        "password",
        "crypto",
        "lottery",
        "winner",
        "click",
        "claim",
    ]

    reasons = []

    for word in suspicious_keywords:
        if word in message:
            reasons.append(f"Suspicious keyword detected: '{word}'")

    # If no keywords detected
    if not reasons:

        if risk_score > 70:
            reasons.append("Message structure resembles common phishing patterns.")
            reasons.append("AI detected urgent call-to-action behaviour.")

        elif risk_score > 40:
            reasons.append("Message wording similar to scam messages.")
            reasons.append("AI model detected suspicious context.")

        else:
            reasons.append("Message structure appears normal.")
            reasons.append("No strong scam indicators detected.")

    return reasons