import pandas as pd
import os
import joblib
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import make_pipeline
from sklearn.metrics import accuracy_score

print("Loading massive review dataset from Kaggle...")
# 1. Load the specific Kaggle CSV from your data folder
df = pd.read_csv('data/fake reviews dataset.csv')

# 2. Clean the data (Drop any empty rows)
df = df.dropna(subset=['text_', 'label'])

# 3. Convert text labels to binary numbers for the math model
# 'OR' = Original (Real) -> 1
# 'CG' = Computer Generated (Fake) -> 0
df['target'] = df['label'].map({'OR': 1, 'CG': 0})

X = df['text_']
y = df['target']

print("Splitting data for testing...")
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

print("Training Random Forest algorithm... this might take 1 to 3 minutes...")
# Random Forest is highly accurate for text classification
model = make_pipeline(
    TfidfVectorizer(max_features=5000, stop_words='english'), 
    RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1) 
)

model.fit(X_train, y_train)

# 4. Test the model's intelligence
predictions = model.predict(X_test)
accuracy = accuracy_score(y_test, predictions)

print("\n--- Training Complete ---")
print(f"Model Accuracy on unseen data: {accuracy * 100:.2f}%")

# 5. Save the heavy-duty model
os.makedirs('models', exist_ok=True) 
joblib.dump(model, 'models/fake_review_model.pkl')
print("Advanced model saved successfully to 'models/fake_review_model.pkl'!")