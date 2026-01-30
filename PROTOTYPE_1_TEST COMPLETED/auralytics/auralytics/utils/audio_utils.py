"""
Audio Processing Utilities
Functions for loading, preprocessing, and analyzing audio files
"""

import numpy as np
import librosa
import soundfile as sf
from pathlib import Path
from typing import Tuple, Optional, Dict, Any
import warnings

warnings.filterwarnings('ignore')


class AudioProcessor:
    """
    Handles all audio processing operations including loading, 
    preprocessing, feature extraction, and quality analysis.
    """
    
    def __init__(self, sample_rate: int = 16000):
        """
        Initialize AudioProcessor
        
        Args:
            sample_rate: Target sample rate for audio processing
        """
        self.sample_rate = sample_rate
        
    def load_audio(self, file_path: str) -> Tuple[np.ndarray, int]:
        """
        Load audio file and return waveform and sample rate
        
        Args:
            file_path: Path to audio file
            
        Returns:
            Tuple of (audio_data, sample_rate)
        """
        try:
            audio, sr = librosa.load(file_path, sr=self.sample_rate, mono=True)
            return audio, sr
        except Exception as e:
            raise ValueError(f"Error loading audio file {file_path}: {str(e)}")
    
    def save_audio(self, audio: np.ndarray, file_path: str, sample_rate: int = None):
        """
        Save audio to file
        
        Args:
            audio: Audio waveform
            file_path: Output file path
            sample_rate: Sample rate (uses default if None)
        """
        sr = sample_rate or self.sample_rate
        sf.write(file_path, audio, sr)
    
    def denoise(self, audio: np.ndarray) -> np.ndarray:
        """
        Apply noise reduction to audio
        
        Args:
            audio: Input audio waveform
            
        Returns:
            Denoised audio
        """
        # Simple spectral gating approach
        # In production, use more sophisticated methods like noisereduce library
        stft = librosa.stft(audio)
        magnitude = np.abs(stft)
        
        # Estimate noise floor from first 0.5 seconds
        noise_sample = magnitude[:, :int(0.5 * self.sample_rate / 512)]
        noise_floor = np.median(noise_sample, axis=1, keepdims=True)
        
        # Apply soft mask
        mask = magnitude / (magnitude + noise_floor)
        cleaned_stft = stft * mask
        
        return librosa.istft(cleaned_stft)
    
    def normalize(self, audio: np.ndarray, target_db: float = -20.0) -> np.ndarray:
        """
        Normalize audio to target dB level
        
        Args:
            audio: Input audio
            target_db: Target dB level
            
        Returns:
            Normalized audio
        """
        # Calculate current RMS
        rms = np.sqrt(np.mean(audio**2))
        
        if rms == 0:
            return audio
        
        # Calculate target RMS from dB
        target_rms = 10 ** (target_db / 20)
        
        # Apply gain
        gain = target_rms / rms
        return audio * gain
    
    def segment_audio(self, audio: np.ndarray, segment_duration: float = 30.0) -> list:
        """
        Segment audio into chunks
        
        Args:
            audio: Input audio
            segment_duration: Duration of each segment in seconds
            
        Returns:
            List of audio segments
        """
        segment_samples = int(segment_duration * self.sample_rate)
        segments = []
        
        for i in range(0, len(audio), segment_samples):
            segment = audio[i:i + segment_samples]
            if len(segment) > 0:
                segments.append(segment)
        
        return segments
    
    def extract_metadata(self, file_path: str) -> Dict[str, Any]:
        """
        Extract metadata from audio file
        
        Args:
            file_path: Path to audio file
            
        Returns:
            Dictionary containing metadata
        """
        path = Path(file_path)
        audio, sr = self.load_audio(file_path)
        
        duration = len(audio) / sr
        
        metadata = {
            "filename": path.name,
            "filepath": str(path.absolute()),
            "file_size_bytes": path.stat().st_size,
            "duration_seconds": duration,
            "sample_rate": sr,
            "channels": 1,  # We force mono
            "samples": len(audio),
            "format": path.suffix,
            "created_timestamp": path.stat().st_ctime,
            "modified_timestamp": path.stat().st_mtime,
        }
        
        return metadata
    
    def calculate_snr(self, audio: np.ndarray) -> float:
        """
        Calculate Signal-to-Noise Ratio
        
        Args:
            audio: Input audio
            
        Returns:
            SNR in dB
        """
        # Estimate signal and noise
        # Signal: high energy frames, Noise: low energy frames
        frame_length = 2048
        hop_length = 512
        
        frames = librosa.util.frame(audio, frame_length=frame_length, hop_length=hop_length)
        frame_energy = np.sum(frames**2, axis=0)
        
        # Top 50% energy = signal, bottom 50% = noise
        threshold = np.median(frame_energy)
        signal_frames = frames[:, frame_energy > threshold]
        noise_frames = frames[:, frame_energy <= threshold]
        
        if signal_frames.size == 0 or noise_frames.size == 0:
            return 0.0
        
        signal_power = np.mean(signal_frames**2)
        noise_power = np.mean(noise_frames**2)
        
        if noise_power == 0:
            return float('inf')
        
        snr = 10 * np.log10(signal_power / noise_power)
        return snr
    
    def extract_mfcc(self, audio: np.ndarray, n_mfcc: int = 40) -> np.ndarray:
        """
        Extract MFCC features
        
        Args:
            audio: Input audio
            n_mfcc: Number of MFCC coefficients
            
        Returns:
            MFCC feature matrix
        """
        mfcc = librosa.feature.mfcc(y=audio, sr=self.sample_rate, n_mfcc=n_mfcc)
        return mfcc
    
    def extract_spectral_features(self, audio: np.ndarray) -> Dict[str, np.ndarray]:
        """
        Extract spectral features for tampering detection
        
        Args:
            audio: Input audio
            
        Returns:
            Dictionary of spectral features
        """
        features = {
            "spectral_centroid": librosa.feature.spectral_centroid(y=audio, sr=self.sample_rate)[0],
            "spectral_rolloff": librosa.feature.spectral_rolloff(y=audio, sr=self.sample_rate)[0],
            "zero_crossing_rate": librosa.feature.zero_crossing_rate(audio)[0],
            "spectral_bandwidth": librosa.feature.spectral_bandwidth(y=audio, sr=self.sample_rate)[0],
            "spectral_contrast": librosa.feature.spectral_contrast(y=audio, sr=self.sample_rate),
        }
        
        return features
    
    def detect_voice_activity(self, audio: np.ndarray, threshold: float = 0.02) -> np.ndarray:
        """
        Detect voice activity in audio
        
        Args:
            audio: Input audio
            threshold: Energy threshold for voice detection
            
        Returns:
            Boolean array indicating voice activity
        """
        frame_length = 2048
        hop_length = 512
        
        frames = librosa.util.frame(audio, frame_length=frame_length, hop_length=hop_length)
        energy = np.sum(frames**2, axis=0)
        
        # Normalize energy
        energy = energy / np.max(energy) if np.max(energy) > 0 else energy
        
        # Voice activity detection
        vad = energy > threshold
        
        return vad

