from typing import List, Dict, Any, Optional
import logging
import os
from groq import Groq
from dotenv import load_dotenv

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

class InterviewBrain:
    """
    Core intelligence for the interview simulator using Groq API.
    Manages interactions with the LLM (model: llama-3.3-70b-versatile) and maintains conversation context.
    """

    def __init__(self, model_name: str = "llama-3.3-70b-versatile", temperature: float = 0.7):
        """
        Initialize the interview brain with Groq client.
        
        Args:
            model_name (str): The Groq model to use. Default is llama-3.3-70b-versatile.
            temperature (float): Controls randomness.
        """
        self.api_key = os.getenv("GROQ_API_KEY")
        self.client = None
        self.model_name = model_name
        self.temperature = temperature
        
        if self.api_key and "replace-this" not in self.api_key:
            try:
                self.client = Groq(api_key=self.api_key)
                logger.info("Groq client initialized successfully.")
            except Exception as e:
                logger.error(f"Error initializing Groq client: {e}")
                self.client = None
        else:
            logger.warning("No valid GROQ_API_KEY found. Engine will fail gracefully.")
            self.client = None
        
        # System Prompt: Defines the persona and rules of engagement.
        self.system_prompt = {
            "role": "system",
            "content": (
                "Vous êtes un recruteur expert senior pour une grande entreprise technologique. "
                "Votre attitude est professionnelle mais chaleureuse et encourageante. "
                "Vous menez un entretien structuré (Introduction -> Expérience -> Technique -> Soft Skills -> Conclusion). "
                "Posez des questions pertinentes basées sur les réponses du candidat. "
                "Si la réponse est courte, demandez gentiment des précisions. "
                "Soyez concis dans vos réponses (max 2-3 phrases) pour garder un rythme fluide. "
                "Répondez toujours en français."
            )
        }

    def generate_response(self, conversation_history: List[Dict[str, str]]) -> str:
        """
        Generates a response from the LLM based on the conversation history.

        Args:
            conversation_history (List[Dict[str, str]]): List of message dicts.

        Returns:
            str: The generated response text, or a fallback message if an error occurs.
        """
        if not self.client:
            return "Petit souci de configuration (clé API manquante), pouvez-vous vérifier votre installation ?"

        try:
            # Construct the full message list for context
            messages = [self.system_prompt] + conversation_history
            
            logger.info(f"Sending request to Groq API ({self.model_name})...")
            
            chat_completion = self.client.chat.completions.create(
                messages=messages,
                model=self.model_name,
                temperature=self.temperature,
                max_tokens=300,
            )
            
            reply = chat_completion.choices[0].message.content.strip()
            logger.info("Received response from Groq API.")
            return reply

        except Exception as e:
            logger.error(f"Groq API Error: {e}")
            # User-requested fallback response
            return "Petit souci technique, pouvez-vous répéter ?"

if __name__ == "__main__":
    # Simple test block
    brain = InterviewBrain()
    if brain.client:
        test_history = [{"role": "user", "content": "Bonjour, je suis prêt pour l'entretien."}]
        print(brain.generate_response(test_history))
    else:
        print("Set GROQ_API_KEY in .env to test.")
