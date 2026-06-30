# Aegis Ambient Clinical Summarizer 🎙️⚕️

A decoupled, end-to-end full-stack AI pipeline designed to eliminate clinical documentation overhead. This application captures real-time doctor-patient verbal encounters, transcribes raw audio waveforms with high precision, dynamically extracts symptoms, and auto-generates structured Electronic Health Record (EHR) summaries. 

---

## 🛑 The Problem
Doctors spend hours every day manually typing patient encounter summaries into Electronic Health Record (EHR) databases instead of focusing directly on patient care. This administrative latency increases clerical overhead and limits direct provider-patient interaction.

## 🚀 The Full-Stack AI Solution
A secure web-portal that records doctor-patient medical conversations, transcribes the spoken text, isolates clinical intents, and automatically generates a structured medical record summary. Moving away from static mock matrices or rigid keyword lookups, this application uses statistical transformer sequence paths to evaluate live conversations on the fly.

---

## 🛠️ System Architecture & ML Pipelines

The application is built on a fully un-mocked architecture dividing core tasks over an asynchronous network pipeline:

* **Frontend Dashboard Interface:** A lightweight, non-framework layout utilizing the HTML5 `MediaRecorder` API to seamlessly hook into local microphone streams and package audio into binary `audio/wav` chunks.
* **Acoustic Transcriber Engine (OpenAI Whisper-Tiny):** An encoder-decoder transformer running on the FastAPI server backend that processes raw audio multi-part `FormData` streams into continuous plain text.
* **Semantic Extraction Pipeline (BART-Large-MNLI):** A zero-shot sequence classification transformer that runs Natural Language Inference (NLI) routines over text streams to isolate symptoms and clinically map relevant medical procedures dynamically.

---

## 📂 Project Directory Structure

```text
Medscribe-EHR/
├── .gitignore
├── README.md
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── app.js
└── backend/
    └── main.py
