# ========================================
# twilio_handler.py
# ========================================

from twilio.rest import Client
from twilio.twiml.voice_response import VoiceResponse
from config import Config
from openai_handler import OpenAIHandler
from excel_manager import ExcelManager
import time
import json



class TwilioHandler:
    def __init__(self):
        print("Initializing Twilio handler...")
        self.client = Client(Config.TWILIO_ACCOUNT_SID, Config.TWILIO_AUTH_TOKEN)
        self.openai_handler = OpenAIHandler()
        self.excel_manager = ExcelManager()
        self.call_states = {}
        print("Twilio handler initialized successfully")
    
    def _log_conversation(self, call_sid, speaker, text, stage):
        """Simple conversation logging"""
        if call_sid not in self.call_states:
            self.call_states[call_sid] = {
                'transcript': [],
                'context': {}
            }
        
        log_entry = {
            'timestamp': time.time(),
            'speaker': speaker,
            'text': text,
            'stage': stage
        }
        
        self.call_states[call_sid]['transcript'].append(log_entry)
        print(f"Logged: {speaker} - {text[:50]}...")
    
    def initiate_call(self, to_number, poi_name, case_number, firm_name, callback_number, caller_name, row_index):
        """Initiate a call to the contact"""
        try:
            from urllib.parse import quote
            
            webhook_url = f"{Config.WEBHOOK_URL}/start_call?poi_name={quote(poi_name)}&caller_name={quote(caller_name)}&case_number={quote(case_number)}&firm_name={quote(firm_name)}&callback_number={quote(callback_number)}&row_index={row_index}"
            
            call = self.client.calls.create(
                url=webhook_url,
                to=to_number,
                from_=Config.TWILIO_PHONE_NUMBER,
                method='POST'
            )
            
            print(f"Call initiated - CallSID: {call.sid}, To: {to_number}")
            return call.sid
            
        except Exception as e:
            print(f"Error initiating call to {to_number}: {str(e)}")
            self.excel_manager.update_status(row_index, "Call Failed")
            return None
    
    def handle_start_call(self, call_sid, poi_name, caller_name, case_number, firm_name, callback_number, row_index):
        """Handle the start of a call - OPTIMIZED FOR REAL-TIME"""
        try:
            # Store basic context
            self.call_states[call_sid] = {
                'poi_name': poi_name,
                'caller_name': caller_name,
                'case_number': case_number,
                'firm_name': firm_name,
                'callback_number': callback_number,
                'row_index': row_index,
                'transcript': [],
                'stage': 'greeting'
            }
            
            # Let OpenAI generate the perfect opening
            opening_message = self.openai_handler.generate_opening(poi_name, caller_name)
            
            self._log_conversation(call_sid, 'AI', opening_message, 'greeting')
            
            response = VoiceResponse()
            
            # OPTIMAL SETTINGS FOR REAL-TIME
            gather = response.gather(
                input='speech',
                timeout=Config.TOTAL_TIMEOUT,          # 8 seconds max
                speech_timeout=Config.SPEECH_TIMEOUT,  # 2 seconds after speech
                action=f"{Config.WEBHOOK_URL}/process_response/{call_sid}",
                method='POST',
                partial_result_timeout=Config.PARTIAL_TIMEOUT  # 3 seconds partial
            )
            
            gather.say(opening_message, voice=Config.VOICE)
            
            # Fallback if no response
            response.say("I didn't hear a response. Goodbye.", voice=Config.VOICE)
            response.hangup()
            
            return str(response)
            
        except Exception as e:
            print(f"Error in handle_start_call: {str(e)}")
            return "<Response><Say>System error. Goodbye.</Say><Hangup/></Response>"
    
    def process_response(self, call_sid, speech_result):
        """Optimized for real-time response processing WITH MEMORY"""
        if call_sid not in self.call_states:
            print(f"Call context not found for {call_sid}")
            response = VoiceResponse()
            response.say("Call error. Goodbye.", voice=Config.VOICE)
            response.hangup()
            return str(response)
        
        call_context = self.call_states[call_sid]
        
        # Log user speech
        self._log_conversation(call_sid, 'User', speech_result, 'response')
        
        # Get conversation history for memory
        conversation_history = call_context.get('transcript', [])
        
        # Let OpenAI handle the entire conversation flow WITH MEMORY
        ai_response_raw = self.openai_handler.generate_response(
            speech_result, 
            call_context['poi_name'],
            call_context['caller_name'],
            call_context['case_number'],
            call_context['firm_name'],
            call_context['callback_number'],
            conversation_history  # PASS THE CONVERSATION HISTORY
        )
        
        try:
            ai_data = json.loads(ai_response_raw)
            ai_message = ai_data['message']
            should_end = ai_data.get('end_call', False)
        except:
            # Fallback if JSON parsing fails
            ai_message = ai_response_raw
            should_end = False
        
        # Log AI response
        self._log_conversation(call_sid, 'AI', ai_message, 'response')
        
        response = VoiceResponse()
        
        if should_end:
            # End the call naturally
            response.say(ai_message, voice=Config.VOICE)
            response.hangup()
            
            # Update Excel status - determine if it's debtor or non-debtor
            actual_recipient = None
            status = "Completed Successfully"
            
            # Check if we confirmed we're speaking with the POI
            transcript_text = " ".join([entry['text'] for entry in conversation_history if entry['speaker'] == 'User'])
            if call_context['poi_name'].lower() in transcript_text.lower():
                actual_recipient = call_context['poi_name']
                status = "Delivered to Debtor"
            else:
                # Try to extract who we actually spoke to
                for entry in conversation_history:
                    if entry['speaker'] == 'User' and ('name is' in entry['text'].lower() or 'i am' in entry['text'].lower()):
                        # Simple extraction logic
                        text = entry['text'].lower()
                        if 'name is' in text:
                            actual_recipient = text.split('name is')[-1].strip()
                        elif 'i am' in text:
                            actual_recipient = text.split('i am')[-1].strip()
                        status = f"Delivered to Non-Debtor"
                        break
            
            self.excel_manager.update_status(
                call_context['row_index'], 
                status,
                actual_recipient
            )
            
        else:
            # Continue the conversation with OPTIMAL TIMING
            gather = response.gather(
                input='speech',
                timeout=Config.TOTAL_TIMEOUT,
                speech_timeout=Config.SPEECH_TIMEOUT,
                action=f"{Config.WEBHOOK_URL}/process_response/{call_sid}",
                method='POST',
                partial_result_timeout=Config.PARTIAL_TIMEOUT
            )
            
            gather.say(ai_message, voice=Config.VOICE)
            
            # Fallback
            response.say("I didn't hear a response. Goodbye.", voice=Config.VOICE)
            response.hangup()
        
        return str(response)
    



