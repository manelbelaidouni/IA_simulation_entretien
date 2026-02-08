from flask import Flask, render_template, request, session, jsonify
import logging
import os
import spacy
from typing import Dict, Any, List
from config import Config
from interview_engine import InterviewBrain

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config.from_object(Config)

# Load NLP for minimal processing.
try:
    nlp = spacy.load("fr_core_news_sm", disable=["parser", "ner"])
except:
    nlp = spacy.blank("fr")

# Initialize the LLM engine
# We use lazy initialization or fail gracefully if no API key is present.
try:
    brain = InterviewBrain(model_name="llama-3.3-70b-versatile")
except Exception as e:
    logger.error(f"Failed to initialize InterviewBrain: {e}")
    brain = None

@app.route('/')
def home():
    """Renders the main interview dashboard."""
    # Reset session history
    session['conversation'] = []
    
    # Initial greeting from the recruiter
    initial_greeting = "Bonjour, bienvenue à cet entretien. Asseyez-vous, je vous en prie. Pouvez-vous vous présenter brièvement ?"
    
    # Add to history
    session['conversation'].append({"role": "assistant", "content": initial_greeting})
    
    return render_template('index.html', initial_message=initial_greeting)

@app.route('/api/chat', methods=['POST'])
def chat():
    """API endpoint for handling chat interactions using LLM."""
    if not brain or not brain.api_key:
        return jsonify({"error": "Service unavailable", "response": "Erreur de configuration API."}), 503

    user_message = request.json.get('message', '')
    
    # 1. Update Conversation History
    conversation = session.get('conversation', [])
    conversation.append({"role": "user", "content": user_message})
    
    # 2. Get LLM Response (Engine handles errors with friendly messages)
    llm_response = brain.generate_response(conversation)
    
    # 3. Post-Processing (NLP Analysis for metrics only)
    # This runs quickly and doesn't block the logic significantly
    metrics = analyze_text_metrics(user_message)
    logger.info(f"User metrics: {metrics}")
    
    # 4. Update History with Assistant Response
    conversation.append({"role": "assistant", "content": llm_response})
    session['conversation'] = conversation
    
    return jsonify({
        "response": llm_response,
        "metrics": metrics
    })

def analyze_text_metrics(text: str) -> Dict[str, Any]:
    """
    Extracts basic metrics from user text using SpaCy.
    """
    try:
        if not text:
            return {"word_count": 0, "tech_density": 0.0}
            
        doc = nlp(text)
        word_count = len([token for token in doc if not token.is_punct])
        # Simple check for tech terms
        tech_terms_count = len([token for token in doc if (token.pos_ in ["NOUN", "PROPN"] and len(token.text) > 4)])
        
        return {
            "word_count": word_count,
            "tech_density": round(tech_terms_count / max(word_count, 1), 2)
        }
    except Exception as e:
        logger.warning(f"Error during metrics analysis (non-blocking): {e}")
        return {"word_count": 0, "tech_density": 0.0}

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(debug=True, host='0.0.0.0', port=port)
