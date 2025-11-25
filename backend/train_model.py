# train_model_rf.py
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
import joblib

# --- Load dataset ---
df = pd.read_csv("ingredients.csv")   # columns: Ingredient, Toxicity
df = df.dropna(subset=["Ingredient", "Toxicity"])

X = df["Ingredient"]
y = df["Toxicity"]

# --- Convert text to TF-IDF features ---
vectorizer = TfidfVectorizer(stop_words="english")
X_tfidf = vectorizer.fit_transform(X)

# --- Split into train/test ---
X_train, X_test, y_train, y_test = train_test_split(X_tfidf, y, test_size=0.2, random_state=42)

# --- Train Random Forest ---
rf = RandomForestClassifier(n_estimators=300, random_state=42)
rf.fit(X_train, y_train)

# --- Evaluate on test set ---
y_pred = rf.predict(X_test)
print("✅ Classification Report:\n")
print(classification_report(y_test, y_pred))

# --- Save model & vectorizer ---
joblib.dump(rf, "toxicity_model_rf.pkl")
joblib.dump(vectorizer, "vectorizer_rf.pkl")
print("✅ Model and vectorizer saved as toxicity_model_rf.pkl and vectorizer_rf.pkl")



