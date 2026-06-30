import os
import datetime
from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from transformers import pipeline

app = FastAPI()

# Enable full cross-origin resource sharing for your local files
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load the zero-shot NLP classification engine
try:
    nlp_classifier = pipeline("zero-shot-classification", model="facebook/bart-large-mnli")
except Exception as e:
    print(f"BART Engine failed to load: {e}")
    nlp_classifier = None

# Initialize your local transcription pipeline (e.g., Whisper)
# If you are using a global variable name like hf_whisper, let's declare it cleanly:
try:
    hf_whisper = pipeline("automatic-speech-recognition", model="openai/whisper-tiny")
except Exception as e:
    print(f"Whisper Engine failed to load: {e}")
    hf_whisper = None

class ParseRequest(BaseModel):
    patient_id: str
    transcript: str

@app.post("/api/transcribe")
async def transcribe_audio(file: UploadFile = File(...)):
    temp_file_path = f"temp_{file.filename}"
    try:
        # Read raw stream bytes from your browser mic
        audio_bytes = await file.read()
        
        if len(audio_bytes) == 0:
            return {"transcript": "[No audio payload received]"}
            
        with open(temp_file_path, "wb") as buffer:
            buffer.write(audio_bytes)
        
        # 🌟 CRUCIAL: Process the actual audio file dynamically
        if hf_whisper:
            result = hf_whisper(temp_file_path)
            transcript_text = result.get("text", "").strip()
        else:
            transcript_text = "[Whisper model pipeline is offline]"

        if os.path.exists(temp_file_path):
            os.remove(temp_file_path)
            
        if not transcript_text:
            transcript_text = "[Audio file chunk processed but text output was blank]"

        return {"transcript": transcript_text}
        
    except Exception as e:
        print(f"Transcription Fault: {e}")
        if os.path.exists(temp_file_path):
            os.remove(temp_file_path)
        return {"transcript": f"[Runtime Exception Error: {str(e)}]"}

@app.post("/api/parse")
async def parse_transcript(request: ParseRequest):
    try:
        text = str(request.transcript or "")
        patient_id = str(request.patient_id or "PT-863")
        current_time = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        # Run classifications over the incoming dynamic text stream
        if nlp_classifier:
            candidate_labels = ["headache", "nausea", "abdominal pain", "fever", "fracture", "dizziness", "cough"]
            res = nlp_classifier(text, candidate_labels=candidate_labels, multi_label=True)
            extracted_symptoms = [label for label, score in zip(res['labels'], res['scores']) if score > 0.65]
            symptoms = ", ".join(extracted_symptoms).title() if extracted_symptoms else "No distinct symptoms flagged."
            
            intent_res = nlp_classifier(text, candidate_labels=["prescribe medication", "order radiology scan", "schedule surgery"])
            top_intent = intent_res['labels'][0]
            plan = "Order radiology scan / X-Ray for diagnostic tracking" if top_intent == "order radiology scan" else "Standard observation protocol."
        else:
            symptoms = "Fallback Mode Activated"
            plan = "Standard Observation Protocol"

        markdown_summary = f"""### 📋 Live NLP Clinical Encounter Summary
**Date:** {current_time}
**Patient ID:** {patient_id}

---

#### 🔍 Model-Extracted Clinical Findings
* **Symptoms Identified (BART):** {symptoms}
* **Raw Transcript Analyzed:** "{text}"

#### 💊 Plan & Clinical Protocol
* **Inferred Action Plan:** {plan}"""

        return {
            "status": "success",
            "saved_file": f"record_{patient_id}.md",
            "markdown_summary": markdown_summary
        }

    except Exception as e:
        return {"status": "error", "markdown_summary": f"### Error processing: {str(e)}"}