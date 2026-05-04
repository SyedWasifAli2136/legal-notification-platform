# ========================================
# main.py
# ========================================

from fastapi import FastAPI, Form, Request
from fastapi.responses import Response
import time
import uvicorn
from twilio_handler import TwilioHandler
from excel_manager import ExcelManager
from config import Config
from twilio.twiml.voice_response import VoiceResponse
from fastapi.middleware.cors import CORSMiddleware 

app = FastAPI()
twilio_handler = TwilioHandler()
excel_manager = ExcelManager()


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods
    allow_headers=["*"],  # Allows all headers
)

@app.post('/webhook')
def webhook(request: Request):
    """Health check endpoint"""
    return {"status": "Webhook active", "timestamp": time.time()}

@app.post('/start_call')
def start_call(request: Request, CallSid: str = Form(...)):
    """Handle incoming call start - SIMPLIFIED"""
    try:
        call_sid = CallSid
        
        # Extract parameters from URL
        poi_name = request.query_params.get('poi_name', 'Unknown')
        caller_name = request.query_params.get('caller_name', 'Representative')
        case_number = request.query_params.get('case_number', 'UNKNOWN')
        firm_name = request.query_params.get('firm_name', 'Law Firm')
        callback_number = request.query_params.get('callback_number', '555-000-0000')   
        row_index = int(request.query_params.get('row_index', '0'))
        
        print(f"Call started - CallSID: {call_sid}, POI: {poi_name}")
        
        # Generate TwiML response
        twiml_response = twilio_handler.handle_start_call(
            call_sid, poi_name, caller_name, case_number, firm_name, callback_number, row_index
        )
        
        return Response(content=twiml_response, media_type="application/xml")
        
    except Exception as e:
        print(f"Error in start_call: {str(e)}")
        error_twiml = "<Response><Say>Application error occurred. Goodbye.</Say><Hangup/></Response>"
        return Response(content=error_twiml, media_type="application/xml")

@app.post('/process_response/{call_sid}')
def process_response(call_sid: str, request: Request, SpeechResult: str = Form(default='')):
    """Process user speech response - SIMPLIFIED"""
    try:
        print(f"Processing speech for {call_sid}: '{SpeechResult}'")
        
        twiml_response = twilio_handler.process_response(call_sid, SpeechResult)
        return Response(content=twiml_response, media_type="application/xml")
    
    except Exception as e:
        print(f"Error in process_response: {str(e)}")
        error_twiml = "<Response><Say>Processing error. Goodbye.</Say><Hangup/></Response>"
        return Response(content=error_twiml, media_type="application/xml")

@app.get('/transcript/{call_sid}')
def get_call_transcript(call_sid: str):
    """Get complete transcript for a call"""
    try:
        if call_sid in twilio_handler.call_states:
            call_data = twilio_handler.call_states[call_sid]
            
            transcript_data = {
                "call_sid": call_sid,
                "poi_name": call_data.get('poi_name', 'Unknown'),
                "caller_name": call_data.get('caller_name', 'Unknown'),
                "case_number": call_data.get('case_number', 'Unknown'),
                "firm_name": call_data.get('firm_name', 'Unknown'),
                "callback_number": call_data.get('callback_number', 'Unknown'),
                "call_status": call_data.get('call_status', 'In Progress'),
                "start_time": call_data.get('start_time'),
                "duration": time.time() - call_data.get('start_time', time.time()),
                "transcript": call_data.get('transcript', []),
                "total_exchanges": len(call_data.get('transcript', [])),
            }
            
            return transcript_data
        else:
            return {"error": "Call not found", "call_sid": call_sid}
    
    except Exception as e:
        print(f"Error retrieving transcript: {str(e)}")
        return {"error": "Failed to retrieve transcript", "call_sid": call_sid}

@app.get('/transcript/{call_sid}/formatted')
def get_formatted_transcript(call_sid: str):
    """Get formatted transcript as readable text"""
    try:
        if call_sid in twilio_handler.call_states:
            call_data = twilio_handler.call_states[call_sid]
            transcript = call_data.get('transcript', [])
            
            # Format transcript as readable text
            formatted_lines = []
            formatted_lines.append(f"=== CALL TRANSCRIPT ===")
            formatted_lines.append(f"Call ID: {call_sid}")
            formatted_lines.append(f"POI: {call_data.get('poi_name', 'Unknown')}")
            formatted_lines.append(f"Caller: {call_data.get('caller_name', 'Unknown')}")
            formatted_lines.append(f"Case: {call_data.get('case_number', 'Unknown')}")
            formatted_lines.append(f"Firm: {call_data.get('firm_name', 'Unknown')}")
            formatted_lines.append(f"Status: {call_data.get('call_status', 'In Progress')}")
            formatted_lines.append(f"Start Time: {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(call_data.get('start_time', time.time())))}")
            formatted_lines.append("=" * 50)
            formatted_lines.append("")
            
            for entry in transcript:
                timestamp = time.strftime('%H:%M:%S', time.localtime(entry['timestamp']))
                speaker = entry['speaker']
                text = entry['text']
                stage = entry.get('stage', 'unknown')
                
                formatted_lines.append(f"[{timestamp}] {speaker} ({stage}): {text}")
            
            formatted_lines.append("")
            formatted_lines.append("=== END TRANSCRIPT ===")
            
            return {
                "call_sid": call_sid,
                "formatted_transcript": "\n".join(formatted_lines)
            }
        else:
            return {"error": "Call not found", "call_sid": call_sid}
    
    except Exception as e:
        print(f"Error formatting transcript: {str(e)}")
        return {"error": "Failed to format transcript", "call_sid": call_sid}

@app.get('/transcripts/all')
def get_all_transcripts():
    """Get list of all available call transcripts"""
    try:
        all_transcripts = []
        
        for call_sid, call_data in twilio_handler.call_states.items():
            summary = {
                "call_sid": call_sid,
                "poi_name": call_data.get('poi_name', 'Unknown'),
                "case_number": call_data.get('case_number', 'Unknown'),
                "call_status": call_data.get('call_status', 'In Progress'),
                "start_time": time.strftime('%Y-%m-%d %H:%M:%S', 
                                         time.localtime(call_data.get('start_time', time.time()))),
                "total_exchanges": len(call_data.get('transcript', [])),
                "duration_minutes": round((time.time() - call_data.get('start_time', time.time())) / 60, 2)
            }
            all_transcripts.append(summary)
        
        return {
            "total_calls": len(all_transcripts),
            "transcripts": all_transcripts
        }
    
    except Exception as e:
        print(f"Error retrieving all transcripts: {str(e)}")
        return {"error": "Failed to retrieve transcripts"}

@app.get('/debug/call_states')
def debug_call_states():
    """Debug endpoint to check current call states"""
    try:
        states_info = {}
        for call_sid, context in twilio_handler.call_states.items():
            states_info[call_sid] = {
                'poi_name': context.get('poi_name', 'Unknown'),
                'stage': context.get('stage', 'Unknown'),
                'transcript_length': len(context.get('transcript', [])),
                'call_status': context.get('call_status', 'Unknown'),
                'has_transcript': 'transcript' in context,
                'context_keys': list(context.keys())
            }
        
        return {
            "total_call_states": len(twilio_handler.call_states),
            "call_states": states_info
        }
    except Exception as e:
        print(f"Error in debug endpoint: {str(e)}")
        return {"error": str(e)}

def start_calling_campaign():
    """Start the automated calling campaign"""
    print("Starting calling campaign...")
    
    df = excel_manager.read_contacts()
    if df is None:
        print("Could not read Excel file")
        return
    
    print(f"Total contacts loaded: {len(df)}")
    
    callable_contacts = df[df['Status'].isin(['Not Called', 'Pending'])]
    print(f"Contacts to call: {len(callable_contacts)}")
    
    for index, row in callable_contacts.iterrows():
        print(f"Calling {row['POI_Name']} at {row['Phone_Number']}...")
        
        call_sid = twilio_handler.initiate_call(
            row['Phone_Number'],
            row['POI_Name'],
            row['Case_Number'],
            row['Firm_Name'],
            row['Callback_Number'],
            row['Caller_Name'],
            index
        )
        
        if call_sid:
            print(f"Call initiated successfully - CallSID: {call_sid}")
            print(f"Waiting {Config.CALL_DELAY} seconds before next call...")
            time.sleep(Config.CALL_DELAY)
        else:
            print(f"Failed to initiate call for {row['POI_Name']}")
            
    print("Calling campaign completed")

if __name__ == '__main__':
    print("Legal Notification System Starting...")
    print("1. Start FastAPI server for webhooks")
    print("2. Run calling campaign")
    
    choice = input("Enter choice (1 or 2): ")
    
    if choice == '1':
        print("Starting FastAPI webhook server...")
        uvicorn.run(app, host="0.0.0.0", port=5000)
    elif choice == '2':
        print("Starting calling campaign...")
        start_calling_campaign()
    else:
        print("Invalid choice")


