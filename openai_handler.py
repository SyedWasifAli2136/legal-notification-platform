# ========================================
# openai_handler.py
# ========================================

import json
from config import Config

class OpenAIHandler:
    def __init__(self):
        self.client = None
        self._initialize_client()
    
    def _initialize_client(self):
        """Initialize OpenAI client"""
        try:
            import openai
            openai.api_key = Config.OPENAI_API_KEY
            self.client = openai
            print("OpenAI client initialized successfully")
        except Exception as e:
            print(f"Failed to initialize OpenAI client: {str(e)}")
            self.client = None
    
    def generate_opening(self, poi_name, caller_name):
        """Generate opening message"""
        prompt = f"""
        You are a professional legal notification agent. You need to start a call with {poi_name}.
        Your name is {caller_name}. Be professional but natural.
        
        Generate a simple opening message to start the conversation.
        """
        
        if not self.client:
            return f"Hello, my name is {caller_name}. May I speak with {poi_name}?"
        
        try:
            response = self.client.ChatCompletion.create(
                model="gpt-4",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=100,
                temperature=0.3
            )
            
            return response.choices[0].message.content.strip()
        
        except Exception as e:
            return f"Hello, my name is {caller_name}. May I speak with {poi_name}?"
    
    def generate_response(self, user_input, poi_name, caller_name, case_number, firm_name, callback_number, conversation_history=None):
        """Let OpenAI handle the entire conversation flow WITH MEMORY"""
        # Build conversation history
        messages = []
        
        # System prompt with context
        system_prompt = f"""
        You are a professional legal notification agent named {caller_name}.
        You are calling {poi_name} about case {case_number} for firm {firm_name}.
        Callback number: {callback_number}
        
        Your goals:
        1. Verify if you're speaking with {poi_name}
        2. Deliver the legal notification
        3. Answer any questions professionally
        4. End the call naturally when appropriate
        
        CRITICAL: You must respond in valid JSON format:
        {{"message": "your response text", "end_call": true}}
        
        Set end_call to true when the conversation should end naturally (notification delivered, person hangs up, etc).
        Set end_call to false to continue the conversation.
        
        Important: Remember the conversation history and don't ask for the same information repeatedly.
        """
        
        messages.append({"role": "system", "content": system_prompt})
        
        # Add conversation history if available
        if conversation_history:
            for entry in conversation_history:
                if entry['speaker'] == 'User':
                    messages.append({"role": "user", "content": entry['text']})
                elif entry['speaker'] == 'AI':
                    messages.append({"role": "assistant", "content": entry['text']})
        
        # Add current user input
        messages.append({"role": "user", "content": user_input})
        
        if not self.client:
            # SIMPLE FALLBACK - No hardcoded names
            return "I understand. Please contact the firm for more information."
        
        try:
            response = self.client.ChatCompletion.create(
                model="gpt-4",
                messages=messages,
                max_tokens=200,
                temperature=0.3
            )
            
            return response.choices[0].message.content.strip()
        
        except Exception as e:
            # SIMPLE FALLBACK - No complex logic
            return "I understand. Please contact the firm for more information."