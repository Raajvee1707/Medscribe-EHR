let mediaRecorder;
let audioChunks = [];
let isRecording = false;

const audioBox = document.getElementById('audioBox');
const recordStatus = document.getElementById('recordStatus');
const transcriptText = document.getElementById('transcriptText');
const markdownOutput = document.getElementById('markdownOutput');
const patientIdInput = document.getElementById('patientId');

audioBox.addEventListener('click', async (e) => {
    e.preventDefault();
    e.stopPropagation();

    if (!isRecording) {
        audioChunks = [];
        try {
            const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
            mediaRecorder = new MediaRecorder(stream);

            mediaRecorder.ondataavailable = (event) => {
                if (event.data && event.data.size > 0) audioChunks.push(event.data);
            };

            mediaRecorder.onstop = async () => {
                const audioBlob = new Blob(audioChunks, { type: 'audio/wav' });
                await sendToLivePipeline(audioBlob);
            };

            mediaRecorder.start(); 
            isRecording = true;
            audioBox.classList.add('recording');
            recordStatus.innerText = "Recording active... Click here to stop.";
        } catch (err) {
            alert("Microphone hardware access denied.");
        }
    } else {
        isRecording = false;
        audioBox.classList.remove('recording');
        recordStatus.innerText = "Processing audio pipelines...";
        
        if (mediaRecorder && mediaRecorder.state !== "inactive") {
            mediaRecorder.stop();
            mediaRecorder.stream.getTracks().forEach(track => track.stop());
        }
    }
});

async function sendToLivePipeline(audioBlob) {
    const patientId = patientIdInput.value.trim() || "PT-863";
    const formData = new FormData();
    formData.append('file', audioBlob, 'encounter.wav');

    try {
        transcriptText.innerText = "Transcribing voice via Whisper...";
        
        // Hits your precise active port 58337
        const res1 = await fetch('http://127.0.0.1:58337/api/transcribe', {
            method: 'POST',
            body: formData
        });
        const data1 = await res1.json();
        
        transcriptText.innerText = data1.transcript;
        transcriptText.classList.remove('placeholder-text');

        markdownOutput.innerHTML = "<p class='placeholder-text'>BART Model extracting semantic entities...</p>";
        
        const res2 = await fetch('http://127.0.0.1:58337/api/parse', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ patient_id: patientId, transcript: data1.transcript })
        });
        const data2 = await res2.json();
        
        // Render markdown text inside the container layout element
        markdownOutput.innerHTML = data2.markdown_summary
            .replace(/### (.*)/g, '<h3>$1</h3>')
            .replace(/\*\*(.*)\*\*/g, '<strong>$1</strong>')
            .replace(/\* (.*)/g, '<li>$1</li>')
            .replace(/---/g, '<hr>');
            
        recordStatus.innerText = "Click icon to record encounter audio";
    } catch (error) {
        console.error("Pipeline breakdown details:", error);
        recordStatus.innerText = "Network pipeline error.";
    }
}