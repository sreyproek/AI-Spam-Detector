# spam_detector.py - CORRECTED VERSION
import json
import re

def load_spam_patterns():
    """Load spam patterns from analysis"""
    try:
        with open('spam_patterns.json', 'r') as f:
            return json.load(f)
    except:
        return None

def detect_spam_improved(text, patterns=None):
    """Improved spam detection using analyzed patterns"""
    text_lower = text.lower()
    spam_score = 0
    found_indicators = []
    
    # Check spam keywords from our analysis
    if patterns and 'spam_keywords' in patterns:
        keyword_matches = [kw for kw in patterns['spam_keywords'][:30] 
                          if kw in text_lower]
        spam_score += len(keyword_matches) * 2
        found_indicators.extend(keyword_matches[:5])
    
    # Check common spam indicators
    spam_indicators = [
        'free', 'win', 'winner', 'won', 'prize', 'cash', 'claim',
        'urgent', 'selected', 'congratulations', 'guaranteed',
        'risk-free', 'toll-free', 'credit card', 'million', 'billion',
        'call now', 'click here', 'limited time', 'special promotion'
    ]
    
    indicator_matches = [ind for ind in spam_indicators if ind in text_lower]
    spam_score += len(indicator_matches)
    found_indicators.extend(indicator_matches)
    
    # Check for URLs
    url_indicators = ['http://', 'https://', 'www.', '.com', '.net', '.org']
    url_matches = [url for url in url_indicators if url in text_lower]
    spam_score += len(url_matches) * 3
    if url_matches:
        found_indicators.append('url')
    
    # Check for phone numbers
    phone_patterns = [r'\b\d{10,}\b', r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b']
    phone_numbers = []
    for pattern in phone_patterns:
        phone_numbers.extend(re.findall(pattern, text))
    spam_score += len(phone_numbers) * 2
    if phone_numbers:
        found_indicators.append('phone_number')
    
    # Check for excessive punctuation (FIXED THIS LINE)
    excl_count = text.count('!')
    if excl_count >= 2:
        spam_score += excl_count
        found_indicators.append(f'excessive_punctuation({excl_count})')
    
    # Check for all caps words (FIXED THIS LINE)
    words = text.split()
    cap_words = [word for word in words if word.isupper() and len(word) > 1]
    if len(cap_words) >= 2:
        spam_score += len(cap_words)
        found_indicators.append(f'all_caps_words({len(cap_words)})')
    
    # Determine if spam
    is_spam = spam_score >= 5
    confidence = min(99, 50 + (spam_score * 5))
    
    # Generate explanation
    if is_spam:
        if spam_score >= 10:
            explanation = "High confidence spam: Contains multiple spam indicators"
        else:
            explanation = "Likely spam: Shows several suspicious patterns"
    else:
        if spam_score <= 2:
            explanation = "Legitimate message: No significant spam indicators"
        else:
            explanation = "Possibly legitimate: Some spam-like elements detected"
    
    return {
        'is_spam': is_spam,
        'confidence': confidence,
        'score': spam_score,
        'indicators': list(set(found_indicators))[:8],  # Remove duplicates
        'explanation': explanation
    }

def analyze_and_save_patterns():
    """Analyze the dataset and save patterns"""
    import pandas as pd
    from collections import Counter
    import re
    
    print("Analyzing spam patterns from dataset...")
    
    try:
        # Load data
        df = pd.read_csv('data/spam.csv', encoding='latin-1')
        df = df[['v1', 'v2']]
        df.columns = ['label', 'message']
        
        # Separate spam and ham
        spam_messages = df[df['label'] == 'spam']['message'].tolist()
        
        # Extract common spam words
        all_spam_text = ' '.join(spam_messages).lower()
        words = re.findall(r'\b[a-z]{3,}\b', all_spam_text)
        
        # Common English words to exclude
        common_words = {'the', 'and', 'for', 'you', 'your', 'have', 'that', 'this',
                       'with', 'from', 'they', 'what', 'when', 'where', 'were', 'will',
                       'just', 'like', 'know', 'then', 'than', 'been', 'good', 'very'}
        
        word_counts = Counter(words)
        spam_keywords = [(word, count) for word, count in word_counts.items() 
                        if word not in common_words and count > 2]
        spam_keywords.sort(key=lambda x: x[1], reverse=True)
        
        # Create patterns dictionary
        patterns = {
            'spam_keywords': [word for word, count in spam_keywords[:50]],
            'dataset_stats': {
                'total_messages': len(df),
                'spam_count': len(spam_messages),
                'ham_count': len(df) - len(spam_messages)
            }
        }
        
        # Save to file
        with open('spam_patterns.json', 'w') as f:
            json.dump(patterns, f, indent=2)
        
        print(f"✅ Saved {len(patterns['spam_keywords'])} spam keywords to spam_patterns.json")
        print(f"📊 Dataset: {patterns['dataset_stats']['total_messages']} total messages")
        print(f"🔴 Spam: {patterns['dataset_stats']['spam_count']} messages")
        print(f"🟢 Ham: {patterns['dataset_stats']['ham_count']} messages")
        
        return patterns
        
    except Exception as e:
        print(f"Error analyzing data: {e}")
        # Create default patterns
        default_patterns = {
            'spam_keywords': ['free', 'win', 'winner', 'prize', 'cash', 'urgent', 'click', 
                            'claim', 'selected', 'congratulations', 'million', 'billion'],
            'dataset_stats': {'total_messages': 0, 'spam_count': 0, 'ham_count': 0}
        }
        with open('spam_patterns.json', 'w') as f:
            json.dump(default_patterns, f, indent=2)
        return default_patterns

if __name__ == "__main__":
    # Test the detector
    print("Testing spam detector...")
    patterns = analyze_and_save_patterns()
    
    test_messages = [
        "Free entry in 2 a wkly comp to win FA Cup final tkts!",
        "Hey, are we meeting tomorrow?",
        "URGENT! You have won a FREE iPhone! Call NOW!!!"
    ]
    
    print("\n" + "="*50)
    print("TEST RESULTS:")
    print("="*50)
    
    for msg in test_messages:
        result = detect_spam_improved(msg, patterns)
        status = "🔴 SPAM" if result['is_spam'] else "🟢 HAM"
        print(f"\n📨 Message: {msg[:50]}...")
        print(f"   Status: {status} ({result['confidence']}% confidence)")
        print(f"   Score: {result['score']}")
        if result['indicators']:
            print(f"   Indicators: {', '.join(result['indicators'])}")