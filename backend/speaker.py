from speechbrain.inference.speaker import EncoderClassifier
import torch
import torchaudio
import numpy as np

# ✅ Fix backend issue - compatible with both old and new torchaudio versions
try:
    torchaudio.set_audio_backend("soundfile")
except AttributeError:
    # torchaudio 2.x removed this method - not needed
    pass

# ✅ Load model once (faster)
classifier = EncoderClassifier.from_hparams(
    source="speechbrain/spkrec-ecapa-voxceleb",
    savedir="tmpdir",
    run_opts={"device": "cpu"}   # change to "cuda" if GPU
)

def detect_speakers(audio_path):

    # ✅ Load audio correctly
    signal = classifier.load_audio(audio_path)  # returns tensor only

    # ✅ Convert to mono if needed
    if len(signal.shape) > 1:
        signal = torch.mean(signal, dim=1, keepdim=True)

    sample_rate = 16000
    chunk_duration = 3  # seconds
    chunk_size = sample_rate * chunk_duration

    speakers = []
    prev_embedding = None
    speaker_id = 1

    for i in range(0, signal.shape[0], chunk_size):
        chunk = signal[i:i + chunk_size]

        if chunk.shape[0] < chunk_size:
            break

        chunk = chunk.unsqueeze(0)

        embedding = classifier.encode_batch(chunk)

        # ✅ Compare with previous speaker
        if prev_embedding is not None:
            similarity = torch.nn.functional.cosine_similarity(
                embedding, prev_embedding
            )

            if similarity < 0.7:  # threshold → new speaker
                speaker_id += 1

        speakers.append({
            "start": round(i / sample_rate, 2),
            "end": round((i + chunk_size) / sample_rate, 2),
            "speaker": f"Speaker {speaker_id}"
        })

        prev_embedding = embedding

    return speakers