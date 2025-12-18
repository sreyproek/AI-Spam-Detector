from flask import Flask, render_template, request, jsonify
import os
import json
import re
from collections import Counter
import pandas as pd

app = Flask(__name__)

# Load patterns at startup
def load_patterns():
    try:
        with open('spam_patterns.json', 'r') as f:
            return json.load(f)
    except:
        return None

patterns = load_patterns()

def detect_spam(message):
    """Main spam detection function"""
    text_lower = message.lower()
    spam_score = 0
    found_indicators = []
    
    # Load patterns if available
    if patterns and 'spam_keywords' in patterns:
        keyword_matches = [kw for kw in patterns['spam_keywords'][:30] 
                          if kw in text_lower]
        spam_score += len(keyword_matches) * 2
        found_indicators.extend(keyword_matches[:5])
    
    # Spam indicators
    spam_indicators = [
        'free', 'win', 'winner', 'won', 'prize', 'cash', '$', 'money',
        'urgent', 'click', 'link', 'http', 'https', 'www.', '.com',
        'subscribe', 'offer', 'limited', 'guaranteed', 'risk-free',
        'buy now', 'act now', 'call now', 'toll-free', 'credit card',
        'password', 'account', 'verify', 'claim', 'selected',
        'congratulations', 'million', 'billion', 'selected'
    ]
    
    indicator_matches = [ind for ind in spam_indicators if ind in text_lower]
    spam_score += len(indicator_matches)
    found_indicators.extend(indicator_matches)
    
    # URL detection
    url_indicators = ['http://', 'https://', 'www.', '.com', '.net', '.org']
    url_matches = [url for url in url_indicators if url in text_lower]
    spam_score += len(url_matches) * 3
    if url_matches:
        found_indicators.append('url')
    
    # Phone number detection
    phone_patterns = [r'\b\d{10,}\b', r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b']
    phone_numbers = []
    for pattern in phone_patterns:
        phone_numbers.extend(re.findall(pattern, message))
    spam_score += len(phone_numbers) * 2
    if phone_numbers:
        found_indicators.append('phone_number')
    
    # Excessive punctuation
    excl_count = message.count('!')
    if excl_count >= 2:
        spam_score += excl_count
        found_indicators.append(f'{excl_count}_exclamation_marks')
    
    # ALL CAPS words
    words = message.split()
    cap_words = [word for word in words if word.isupper() and len(word) > 1]
    if len(cap_words) >= 2:
        spam_score += len(cap_words)
        found_indicators.append(f'{len(cap_words)}_all_caps_words')
    
    # Determine result
    is_spam = spam_score >= 5
    confidence = min(99, 50 + (spam_score * 5))
    
    # Explanation
    if is_spam:
        if spam_score >= 10:
            explanation = "HIGH CONFIDENCE SPAM: Multiple strong indicators detected"
        else:
            explanation = "LIKELY SPAM: Several suspicious patterns found"
    else:
        if spam_score <= 2:
            explanation = "LEGITIMATE: No significant spam indicators"
        else:
            explanation = "PROBABLY LEGITIMATE: Few minor indicators"
    
    return {
        'is_spam': is_spam,
        'confidence': confidence,
        'score': spam_score,
        'indicators': list(set(found_indicators))[:6],
        'explanation': explanation
    }

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    if request.method == 'POST':
        message = request.form.get('message', '')
        
        if not message.strip():
            return jsonify({'error': 'Please enter a message', 'status': 'error'})
        
        try:
            result = detect_spam(message)
            result['status'] = 'success'
            result['message_preview'] = message[:100] + ('...' if len(message) > 100 else '')
            
            return jsonify(result)
            
        except Exception as e:
            print(f"Error: {e}")
            return jsonify({'error': 'Prediction failed', 'status': 'error'})

@app.route('/analyze')
def analyze_data():
    """Endpoint to show dataset analysis"""
    try:
        df = pd.read_csv('data/spam.csv', encoding='latin-1')
        df = df[['v1', 'v2']]
        df.columns = ['label', 'message']
        
        spam_count = len(df[df['label'] == 'spam'])
        ham_count = len(df[df['label'] == 'ham'])
        total = len(df)
        
        return jsonify({
            'total_messages': total,
            'spam_count': spam_count,
            'ham_count': ham_count,
            'spam_percentage': round(spam_count/total*100, 2),
            'sample_spam': df[df['label'] == 'spam']['message'].head(3).tolist(),
            'sample_ham': df[df['label'] == 'ham']['message'].head(3).tolist()
        })
    except Exception as e:
        return jsonify({'error': str(e)})

@app.route('/test')
def test_endpoint():
    """Test endpoint with sample messages"""
    test_cases = [
        "Free entry in 2 a wkly comp to win FA Cup final tkts 21st May 2005",
        "Ok lar... Joking wif u oni....",
        "URGENT! You have won a 1 week FREE membership in our $100,000 Prize",
        "I'm gonna be home soon and i don't want to talk about this stuff"
    ]
    
    results = []
    for msg in test_cases:
        result = detect_spam(msg)
        result['test_message'] = msg[:50] + '...' if len(msg) > 50 else msg
        results.append(result)
    
    return jsonify({'test_results': results})

def generate_patterns_from_data():
    """Generate spam patterns from dataset"""
    print("Generating patterns from spam.csv...")
    try:
        df = pd.read_csv('data/spam.csv', encoding='latin-1')
        df = df[['v1', 'v2']]
        df.columns = ['label', 'message']
        
        spam_text = ' '.join(df[df['label'] == 'spam']['message'].tolist()).lower()
        words = re.findall(r'\b[a-z]{3,}\b', spam_text)
        
        common_words = {'the', 'and', 'for', 'you', 'your', 'have', 'that', 'this'}
        word_counts = Counter(words)
        
        spam_keywords = [(word, count) for word, count in word_counts.items() 
                        if word not in common_words and count > 2]
        spam_keywords.sort(key=lambda x: x[1], reverse=True)
        
        patterns = {
            'spam_keywords': [word for word, count in spam_keywords[:50]],
            'total_keywords': len(spam_keywords),
            'dataset_size': len(df),
            'spam_count': len(df[df['label'] == 'spam'])
        }
        
        with open('spam_patterns.json', 'w') as f:
            json.dump(patterns, f, indent=2)
        
        print(f"✅ Generated {len(patterns['spam_keywords'])} spam keywords")
        return patterns
        
    except Exception as e:
        print(f"Error generating patterns: {e}")
        return None

if __name__ == '__main__':
    # Create necessary directories
    os.makedirs('models', exist_ok=True)
    os.makedirs('templates', exist_ok=True)
    
    print("="*60)
    print("🚀 AI Spam Detector - Complete Project")
    print("="*60)
    
    # Generate patterns if not exists
    if not os.path.exists('spam_patterns.json'):
        print("Generating spam patterns from your dataset...")
        generate_patterns_from_data()
    
    print("\n✅ System Ready!")
    print("📊 Access dataset analysis: http://localhost:5000/analyze")
    print("🧪 Test endpoint: http://localhost:5000/test")
    print("🔍 Main interface: http://localhost:5000")
    print("="*60)
    
    # Run the app
    app.run(debug=True, port=5000)