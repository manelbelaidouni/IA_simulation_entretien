import os

class Config:
    """
    Configuration settings for the HR-Bot-Core application.
    """
    # Security: In a real production environment, this should be an environment variable.
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'super-secret-key-for-dev'
    
    # NLP Settings
    SPACY_MODEL = "fr_core_news_sm"
    MIN_WORD_COUNT = 15
    
    # Interview Stages
    STAGES = [
        "introduction",
        "experience",
        "technique",
        "soft_skills",
        "conclusion"
    ]
    
    # Debug Mode
    DEBUG = True
