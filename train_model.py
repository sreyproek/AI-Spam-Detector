import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
import pickle
import nltk
from nltk.corpus import stopwords
import string
import warnings
warnings.filterwarnings('ignore')

# Download stopwords if not already downloaded
nltk.download('stopwords', quiet=True)

def load_your_data():
    """Load your spam.csv dataset"""
    try:
        # Load the CSV file
        df = pd.read_csv('data/spam.csv', encoding='latin-1')
        
        # Keep only relevant columns
        df = df[['v1', 'v2']]
        
        # Rename columns for clarity
        df.columns = ['label', 'message']
        
        # Convert labels to binary (0=ham, 1=spam)
        df['label'] = df['label'].map({'ham': 0, 'spam': 1})
        
        print(f"Dataset loaded successfully!")
        print(f"Total messages: {len(df)}")
        print(f"Ham messages: {len(df[df['label']==0])}")
        print(f"Spam messages: {len(df[df['label']==1])}")
        print(f"Spam percentage: {(len(df[df['label']==1])/len(df)*100):.2f}%")
        
        return df
    
    except Exception as e:
        print(f"Error loading data: {e}")
        print("Creating sample data as fallback...")
        return load_sample_data()

def load_sample_data():
    """Fallback function if your data fails to load"""
    data = {
        'message': [
            "WINNER!! You've won $1000 cash! Call now to claim.",
            "URGENT: Your account needs verification. Click link.",
            "Free iPhone! Just pay shipping. Limited time offer.",
            "Congratulations! You won a free gift card.",
            "Claim your prize worth $5000. Call 555-1234.",
            "Hey, are we meeting tomorrow for lunch?",
            "Don't forget to buy milk on your way home.",
            "Meeting rescheduled to 3 PM tomorrow.",
            "Can you send me the report by EOD?",
            "Thanks for your help with the project yesterday."
        ],
        'label': [1, 1, 1, 1, 1, 0, 0, 0, 0, 0]
    }
    return pd.DataFrame(data)

def preprocess_text(text):
    """Clean and preprocess text"""
    if not isinstance(text, str):
        return ""
    
    # Convert to lowercase
    text = text.lower()
    
    # Remove punctuation
    text = ''.join([char for char in text if char not in string.punctuation])
    
    # Remove stopwords
    stop_words = set(stopwords.words('english'))
    words = text.split()
    words = [word for word in words if word not in stop_words]
    
    return ' '.join(words)

def train_spam_model():
    """Train the spam detection model with your data"""
    # Load your data
    df = load_your_data()
    
    # Display sample messages
    print("\nSample messages from your dataset:")
    print("="*50)
    print("Ham examples:")
    for msg in df[df['label']==0]['message'].head(3).values:
        print(f"  - {msg[:60]}...")
    
    print("\nSpam examples:")
    for msg in df[df['label']==1]['message'].head(3).values:
        print(f"  - {msg[:60]}...")
    
    # Preprocess all messages
    print("\nPreprocessing messages...")
    df['processed_text'] = df['message'].apply(preprocess_text)
    
    # Split data into training and testing sets
    X = df['processed_text']
    y = df['label']
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    print(f"\nTraining set size: {len(X_train)} messages")
    print(f"Testing set size: {len(X_test)} messages")
    
    # Vectorize text using TF-IDF
    print("\nVectorizing text (converting words to numbers)...")
    vectorizer = TfidfVectorizer(
        max_features=3000,  # Use top 3000 words
        stop_words='english',
        ngram_range=(1, 2)  # Consider single words and pairs
    )
    
    X_train_vec = vectorizer.fit_transform(X_train)
    X_test_vec = vectorizer.transform(X_test)
    
    # Train model - using both Naive Bayes and Logistic Regression
    print("\nTraining models...")
    
    # Model 1: Naive Bayes (fast and works well for text)
    nb_model = MultinomialNB(alpha=0.1)
    nb_model.fit(X_train_vec, y_train)
    
    # Model 2: Logistic Regression (often more accurate)
    lr_model = LogisticRegression(max_iter=1000, random_state=42)
    lr_model.fit(X_train_vec, y_train)
    
    # Evaluate both models
    print("\n" + "="*50)
    print("MODEL EVALUATION")
    print("="*50)
    
    for model_name, model in [("Naive Bayes", nb_model), ("Logistic Regression", lr_model)]:
        y_pred = model.predict(X_test_vec)
        accuracy = accuracy_score(y_test, y_pred)
        
        print(f"\n{model_name}:")
        print(f"  Accuracy: {accuracy:.4f}")
        print(f"  Classification Report:")
        report = classification_report(y_test, y_pred, target_names=['Ham', 'Spam'], output_dict=True)
        print(f"    - Ham precision: {report['Ham']['precision']:.4f}")
        print(f"    - Spam precision: {report['Spam']['precision']:.4f}")
        print(f"    - Ham recall: {report['Ham']['recall']:.4f}")
        print(f"    - Spam recall: {report['Spam']['recall']:.4f}")
    
    # Choose the best model (Logistic Regression is usually better)
    print("\n" + "="*50)
    print("SELECTING LOGISTIC REGRESSION AS FINAL MODEL")
    print("="*50)
    
    # Save the Logistic Regression model
    import os
    os.makedirs('models', exist_ok=True)
    
    with open('models/spam_model.pkl', 'wb') as f:
        pickle.dump(lr_model, f)
    
    with open('models/vectorizer.pkl', 'wb') as f:
        pickle.dump(vectorizer, f)
    
    # Also save feature names for debugging
    feature_names = vectorizer.get_feature_names_out()
    with open('models/feature_names.pkl', 'wb') as f:
        pickle.dump(feature_names, f)
    
    print("\n✅ Model training completed!")
    print(f"Model saved to: models/spam_model.pkl")
    print(f"Vectorizer saved to: models/vectorizer.pkl")
    
    # Test with some examples
    print("\n" + "="*50)
    print("TESTING WITH EXAMPLE MESSAGES")
    print("="*50)
    
    test_messages = [
        "Free entry in 2 a wkly comp to win FA Cup final tkts",
        "Hey, are we meeting tomorrow?",
        "URGENT! You have won a 1 week FREE membership",
        "Can you call me when you're free?",
        "Congratulations! You've been selected for a free iPhone"
    ]
    
    for msg in test_messages:
        processed = preprocess_text(msg)
        vectorized = vectorizer.transform([processed])
        prediction = lr_model.predict(vectorized)[0]
        probability = lr_model.predict_proba(vectorized)[0]
        
        result = "SPAM" if prediction == 1 else "HAM"
        confidence = probability[1] if prediction == 1 else probability[0]
        
        print(f"\nMessage: {msg[:50]}...")
        print(f"  Prediction: {result}")
        print(f"  Confidence: {confidence:.2%}")
    
    return lr_model, vectorizer

if __name__ == "__main__":
    print("🚀 Starting Spam Detector Model Training...")
    print("="*60)
    model, vectorizer = train_spam_model()