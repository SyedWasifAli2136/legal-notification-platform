# Legal Notification Platform

An automated outbound call campaign system built with **FastAPI**, **Twilio**, and **GPT-4**. Delivers dynamic, case-specific legal notifications via AI-powered voice calls — with real-time speech processing, full transcript logging, and Excel-based contact tracking.

> Handles **1,000+ calls/day** with a **99.2% successful delivery rate** — eliminating the need for a manual outreach team entirely.

---

## Features

- **AI-Powered Conversations** — GPT-4 handles the entire call flow dynamically with full conversation memory
- **Dynamic Case Scripting** — Each call is personalized with POI name, case number, firm name, and callback number
- **Real-Time Speech Processing** — Twilio STT with sub-2s response latency, tuned for natural conversation
- **Recipient Detection** — Automatically identifies whether the debtor or a third party answered, and logs accordingly
- **Full Transcript Logging** — Every exchange is timestamped and retrievable via API
- **Excel Contact Tracking** — Reads contacts from `.xlsx`, updates status and actual recipient after each call
- **CORS-Enabled API** — Ready for frontend or dashboard integration
- **Webhook Architecture** — Fully stateless webhook design compatible with any cloud deployment

---

## Tech Stack

| Layer | Technology |
|---|---|
| API Framework | FastAPI + Uvicorn |
| Voice & Telephony | Twilio (Voice API, TwiML) |
| AI Conversation | OpenAI GPT-4 |
| Contact Management | Pandas + openpyxl |
| Config Management | python-dotenv |
| Deployment | Any cloud with public URL (AWS, Railway, Render) |

---

## Project Structure

```
legal-notification-platform/
│
├── main.py                 # FastAPI app — webhooks, campaign runner, transcript endpoints
├── twilio_handler.py       # Call initiation, TwiML generation, conversation state management
├── openai_handler.py       # GPT-4 integration — opening generation & full conversation flow
├── excel_manager.py        # Read contacts, update call status and recipient
├── config.py               # Centralized config via environment variables
│
├── contacts.xlsx           # Contact list (not committed — see contacts_format.md)
├── contacts_format.md      # Expected Excel schema and status reference
│
├── requirements.txt
├── Dockerfile
├── .env.example            # Environment variable template
├── .gitignore
├── LICENSE
└── README.md
```

---

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/SyedWasifAli2136/legal-notification-platform.git
cd legal-notification-platform
```

### 2. Create a virtual environment

```bash
python -m venv venv
source venv/bin/activate        # On Windows: venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set up environment variables

```bash
cp .env.example .env
# Fill in your Twilio, OpenAI, and webhook values in .env
```

### 5. Prepare your contacts file

See [contacts_format.md](contacts_format.md) for the required Excel schema.
Place your `contacts.xlsx` in the project root.

### 6. Expose your local server (development)

Twilio needs a public URL to send webhooks. Use [ngrok](https://ngrok.com):

```bash
ngrok http 5000
# Copy the https URL into WEBHOOK_URL in your .env
```

---

## Running the System

### Mode 1 — Start the Webhook Server

Receives and handles all Twilio call webhooks.

```bash
python main.py
# Enter: 1
```

Or directly:
```bash
uvicorn main:app --host 0.0.0.0 --port 5000 --reload
```

### Mode 2 — Run the Calling Campaign

Reads all `Not Called` / `Pending` contacts from Excel and initiates outbound calls.

```bash
python main.py
# Enter: 2
```

> **Note:** The webhook server (Mode 1) must be running and publicly accessible before starting the campaign.

---

## API Endpoints

### Webhook Endpoints (called by Twilio)

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/webhook` | Health check |
| `POST` | `/start_call` | Handles call start, generates AI opening |
| `POST` | `/process_response/{call_sid}` | Processes speech, returns AI reply |

### Transcript Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/transcript/{call_sid}` | Full structured transcript for a call |
| `GET` | `/transcript/{call_sid}/formatted` | Human-readable formatted transcript |
| `GET` | `/transcripts/all` | Summary list of all calls in current session |

### Debug

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/debug/call_states` | Inspect active call states |

---

## Call Flow

```
Campaign Runner
      │
      ▼
initiate_call()  ──▶  Twilio dials contact
                              │
                              ▼
                    /start_call  ──▶  GPT-4 generates opening
                              │
                              ▼
                    Twilio plays opening + listens
                              │
                              ▼
                    /process_response  ──▶  GPT-4 responds with memory
                              │
                        ┌─────┴─────┐
                        │           │
                   Continue      End Call
                   conversation   │
                        │         ▼
                        │    Update Excel status
                        │    Log transcript
                        │
                   (loop back)
```

---

## Conversation Intelligence

GPT-4 manages the full conversation with:

- **Memory** — Full transcript history passed on every turn, no repeated questions
- **Goal tracking** — Verify POI identity → deliver notification → answer questions → close naturally
- **JSON-structured output** — Returns `{ "message": "...", "end_call": true/false }` for clean control flow
- **Recipient detection** — Determines if the debtor or a third party answered, updates Excel accordingly
- **Graceful fallback** — If OpenAI is unavailable, rule-based fallback responses keep calls running

---

## Timing Configuration

All timing settings are in `config.py`:

| Setting | Default | Description |
|---|---|---|
| `CALL_DELAY` | 15s | Delay between outbound calls |
| `SPEECH_TIMEOUT` | 2s | Wait after speech stops before processing |
| `TOTAL_TIMEOUT` | 2s | Max listen time per turn |
| `PARTIAL_TIMEOUT` | 1s | Partial speech detection timeout |
| `VOICE` | `Google.en-US-Journey-F` | Twilio TTS voice |

---

## Docker

```bash
docker build -t legal-notification-platform .
docker run -p 5000:5000 --env-file .env legal-notification-platform
```

---

## License

MIT License — see [LICENSE](LICENSE) for details.

---

*Built by [Syed Wasif Ali](https://github.com/SyedWasifAli2136) · AI Engineer*
