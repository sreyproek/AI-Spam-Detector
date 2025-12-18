#  AI Spam Message Detector
An AI-powered spam detection system that identifies spam messages using machine learning and rule-based analysis.

## Features
- **Real-time Detection**: Instantly analyzes messages for spam indicators
- **Web Interface**: User-friendly web application built with Flask
- **Multiple Detection Methods**: Combines rule-based and ML approaches
- **Confidence Scoring**: Shows how sure the system is about its prediction
- **Explainable AI**: Displays which indicators triggered the detection
- **Dataset Analysis**: Built using 5,574 real SMS messages

## Dataset
The system is trained on the **SMS Spam Collection Dataset**:
- **Total Messages**: 5,574
- **Spam Messages**: 747 (13.4%)
- **Ham Messages**: 4,827 (86.6%)
- **Source**: UCI Machine Learning Repository

## Technologies Used
- **Python 3.11+** - Core programming language
- **Flask** - Web framework for the interface
- **Pandas** - Data manipulation and analysis
- **Scikit-learn** - Machine learning algorithms
- **NLTK** - Natural Language Processing
- **HTML/CSS/JavaScript** - Frontend development

## Quick Start
### Prerequisites
- Python 3.11 or higher
- pip package manager

### Installation

1. **Clone the repository**
   
   git clone https://github.com/sreyproek/AI-Spam-Detector.git
   
   cd AI-Spam-Detector

2. Create virtual environment
   python -m venv venv

3. Install dependencies
   pip install -r requirements.txt

4. Run the application
   python app.py

5. Open your browser and go to:
   http://localhost:5000

   
