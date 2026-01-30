import librosa, librosa.display
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import joblib

# -------------------------------------------------------
# ✅ Load trained LightGBM model
# -------------------------------------------------------
model = joblib.load("deepfake_lightgbm.pkl")


# -------------------------------------------------------
# ✅ Feature extraction (MUST MATCH TRAINING DATA)
# -------------------------------------------------------
def extract_features(y, sr):
    """Extract same features used while training LightGBM"""
    
    # MFCCs (13 coefficients)
    mfcc = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13)
    mfcc_means = np.mean(mfcc, axis=1)

    # Spectral features
    spectral_centroid = np.mean(librosa.feature.spectral_centroid(y=y, sr=sr))
    spectral_flatness = np.mean(librosa.feature.spectral_flatness(y=y))
    spectral_rolloff = np.mean(librosa.feature.spectral_rolloff(y=y, sr=sr))
    spectral_contrast = np.mean(librosa.feature.spectral_contrast(y=y, sr=sr))
    zero_crossing_rate = np.mean(librosa.feature.zero_crossing_rate(y=y))
    rms_energy = np.mean(librosa.feature.rms(y=y))

    # Return flat fixed-length vector
    return np.hstack([
        mfcc_means,
        spectral_centroid,
        spectral_flatness,
        spectral_rolloff,
        spectral_contrast,
        zero_crossing_rate,
        rms_energy
    ])


# -------------------------------------------------------
# ✅ Segment-wise Deepfake detection + visualization
# -------------------------------------------------------
def analyze_audio(file_path, segment_duration=2.0):
    y, sr = librosa.load(file_path, sr=22050)
    segment_samples = int(segment_duration * sr)
    num_segments = len(y) // segment_samples

    results = []

    # Plot waveform
    plt.figure(figsize=(14, 6))
    librosa.display.waveshow(y, sr=sr, alpha=0.4)

    for i in range(num_segments):
        start = i * segment_samples
        end = (i + 1) * segment_samples
        segment = y[start:end]

        # Extract features for the segment
        feats = extract_features(segment, sr)
        feats = np.array(feats).reshape(1, -1)

        # Predict probability
        prob_fake = model.predict_proba(feats)[0][1]
        label = "FAKE" if prob_fake > 0.50 else "REAL"

        results.append((i, label, float(prob_fake)))

        # Highlight region
        color = "red" if label == "FAKE" else "green"
        plt.axvspan(start / sr, end / sr, alpha=0.4, color=color)

    plt.title("Auralytics: AI / Deepfake Audio Detection")
    plt.xlabel("Time (seconds)")
    plt.legend(handles=[
        Patch(color='green', label='Real Human Voice'),
        Patch(color='red', label='AI / Deepfake / Edited')
    ])
    plt.show()

    return results


# -------------------------------------------------------
# ✅ RUN TEST
# -------------------------------------------------------
file = "C:/Users/HARINI SRI/Music/fake/Aurther.wav"   # Change to your file
output = analyze_audio(file)
print("\nDETECTION RESULT:\n", output)
