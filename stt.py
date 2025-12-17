import sounddevice as sd
import vosk
import queue
import json

# Queue to hold audio data
q = queue.Queue()

# Callback to stream audio into the queue
def callback(indata, frames, time, status):
    if status:
        print(status, flush=True)
    q.put(bytes(indata))

# Load Vosk model
model = vosk.Model("models/vosk-model-small-en-us-0.15")
rec = vosk.KaldiRecognizer(model, 16000)  # 16kHz sample rate

# Open microphone stream
with sd.RawInputStream(samplerate=16000, blocksize=8000, dtype='int16',
                       channels=1, callback=callback):
    print("Listening... Press Ctrl+C to stop.")
    while True:
        data = q.get()
        if rec.AcceptWaveform(data):
            result = json.loads(rec.Result())
            print("Recognized:", result.get("text", ""))
        else:
            partial = json.loads(rec.PartialResult())
            print("Partial:", partial.get("partial", ""), end="\r")
