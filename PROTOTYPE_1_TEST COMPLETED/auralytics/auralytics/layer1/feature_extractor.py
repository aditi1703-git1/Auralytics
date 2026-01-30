"""
Feature Extractor - Layer 1
Extracts comprehensive audio features for model training
"""

import numpy as np
import librosa
import soundfile as sf
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import pandas as pd
from scipy import stats


class FeatureExtractor:
    """
    Extracts audio features for deepfake and tampering detection
    Supports MFCCs, spectral features, temporal features, and more
    """
    
    def __init__(self, sample_rate: int = 16000, logger=None):
        """
        Initialize Feature Extractor
        
        Args:
            sample_rate: Target sample rate for audio
            logger: Logger instance for audit trail
        """
        self.sample_rate = sample_rate
        self.logger = logger
        
        if self.logger:
            self.logger.log_event("feature_extractor_initialized", {"sample_rate": sample_rate})

    def extract_all_features_from_array(self, audio: np.ndarray, sr: int) -> Dict:
        """
        Extract all features from an audio array (for real-time/segment processing)

        Args:
            audio: Audio waveform array
            sr: Sample rate

        Returns:
            Dictionary of extracted features
        """
        features = {}

        # MFCC features
        features.update(self.extract_mfcc_features(audio, sr))

        # Spectral features
        features.update(self.extract_spectral_features(audio, sr))

        # Temporal features
        features.update(self.extract_temporal_features(audio, sr))

        # Harmonic and percussive features
        features.update(self.extract_harmonic_percussive_features(audio, sr))

        # Chroma features
        features.update(self.extract_chroma_features(audio, sr))

        # Zero crossing rate
        features.update(self.extract_zcr_features(audio))

        # Metadata
        features['duration'] = len(audio) / sr
        features['sample_rate'] = sr

        return features

    def extract_all_features(self, audio_path: str) -> Dict:
        """
        Extract all available features from audio file
        
        Args:
            audio_path: Path to audio file
            
        Returns:
            Dictionary of extracted features
        """
        # Load audio
        audio, sr = librosa.load(audio_path, sr=self.sample_rate)
        
        features = {}
        
        # MFCC features
        features.update(self.extract_mfcc_features(audio, sr))
        
        # Spectral features
        features.update(self.extract_spectral_features(audio, sr))
        
        # Temporal features
        features.update(self.extract_temporal_features(audio, sr))
        
        # Harmonic and percussive features
        features.update(self.extract_harmonic_percussive_features(audio, sr))
        
        # Chroma features
        features.update(self.extract_chroma_features(audio, sr))
        
        # Zero crossing rate
        features.update(self.extract_zcr_features(audio))
        
        # Metadata
        features['duration'] = len(audio) / sr
        features['sample_rate'] = sr
        
        if self.logger:
            self.logger.log_event("features_extracted", {
                "audio_path": audio_path,
                "feature_count": len(features)
            })
        
        return features
    
    def extract_mfcc_features(self, audio: np.ndarray, sr: int, n_mfcc: int = 13) -> Dict:
        """
        Extract MFCC (Mel-Frequency Cepstral Coefficients) features
        
        Args:
            audio: Audio waveform
            sr: Sample rate
            n_mfcc: Number of MFCCs to extract
            
        Returns:
            Dictionary of MFCC statistics
        """
        mfccs = librosa.feature.mfcc(y=audio, sr=sr, n_mfcc=n_mfcc)
        
        features = {}
        for i in range(n_mfcc):
            features[f'mfcc_{i}_mean'] = np.mean(mfccs[i])
            features[f'mfcc_{i}_std'] = np.std(mfccs[i])
            features[f'mfcc_{i}_max'] = np.max(mfccs[i])
            features[f'mfcc_{i}_min'] = np.min(mfccs[i])
        
        # Overall MFCC statistics
        features['mfcc_mean'] = np.mean(mfccs)
        features['mfcc_std'] = np.std(mfccs)
        features['mfcc_var'] = np.var(mfccs)
        
        return features
    
    def extract_spectral_features(self, audio: np.ndarray, sr: int) -> Dict:
        """
        Extract spectral features
        
        Args:
            audio: Audio waveform
            sr: Sample rate
            
        Returns:
            Dictionary of spectral features
        """
        features = {}
        
        # Spectral centroid
        spectral_centroid = librosa.feature.spectral_centroid(y=audio, sr=sr)[0]
        features['spectral_centroid_mean'] = np.mean(spectral_centroid)
        features['spectral_centroid_std'] = np.std(spectral_centroid)
        features['spectral_centroid_max'] = np.max(spectral_centroid)
        features['spectral_centroid_min'] = np.min(spectral_centroid)
        
        # Spectral rolloff
        spectral_rolloff = librosa.feature.spectral_rolloff(y=audio, sr=sr)[0]
        features['spectral_rolloff_mean'] = np.mean(spectral_rolloff)
        features['spectral_rolloff_std'] = np.std(spectral_rolloff)
        features['spectral_rolloff_max'] = np.max(spectral_rolloff)
        features['spectral_rolloff_min'] = np.min(spectral_rolloff)
        
        # Spectral bandwidth
        spectral_bandwidth = librosa.feature.spectral_bandwidth(y=audio, sr=sr)[0]
        features['spectral_bandwidth_mean'] = np.mean(spectral_bandwidth)
        features['spectral_bandwidth_std'] = np.std(spectral_bandwidth)
        
        # Spectral contrast
        spectral_contrast = librosa.feature.spectral_contrast(y=audio, sr=sr)
        features['spectral_contrast_mean'] = np.mean(spectral_contrast)
        features['spectral_contrast_std'] = np.std(spectral_contrast)
        
        # Spectral flatness
        spectral_flatness = librosa.feature.spectral_flatness(y=audio)[0]
        features['spectral_flatness_mean'] = np.mean(spectral_flatness)
        features['spectral_flatness_std'] = np.std(spectral_flatness)
        
        return features
    
    def extract_temporal_features(self, audio: np.ndarray, sr: int) -> Dict:
        """
        Extract temporal features
        
        Args:
            audio: Audio waveform
            sr: Sample rate
            
        Returns:
            Dictionary of temporal features
        """
        features = {}
        
        # RMS energy
        rms = librosa.feature.rms(y=audio)[0]
        features['rms_mean'] = np.mean(rms)
        features['rms_std'] = np.std(rms)
        features['rms_max'] = np.max(rms)
        features['rms_min'] = np.min(rms)
        
        # Energy
        energy = np.sum(audio ** 2) / len(audio)
        features['energy'] = energy
        
        # Amplitude statistics
        features['amplitude_mean'] = np.mean(np.abs(audio))
        features['amplitude_std'] = np.std(audio)
        features['amplitude_max'] = np.max(np.abs(audio))
        features['amplitude_min'] = np.min(np.abs(audio))
        
        # Temporal envelope
        envelope = np.abs(librosa.onset.onset_strength(y=audio, sr=sr))
        features['envelope_mean'] = np.mean(envelope)
        features['envelope_std'] = np.std(envelope)
        
        return features
    
    def extract_harmonic_percussive_features(self, audio: np.ndarray, sr: int) -> Dict:
        """
        Extract harmonic and percussive features
        
        Args:
            audio: Audio waveform
            sr: Sample rate
            
        Returns:
            Dictionary of harmonic/percussive features
        """
        features = {}
        
        # Separate harmonic and percussive components
        harmonic, percussive = librosa.effects.hpss(audio)
        
        # Harmonic features
        features['harmonic_mean'] = np.mean(np.abs(harmonic))
        features['harmonic_std'] = np.std(harmonic)
        features['harmonic_energy'] = np.sum(harmonic ** 2) / len(harmonic)
        
        # Percussive features
        features['percussive_mean'] = np.mean(np.abs(percussive))
        features['percussive_std'] = np.std(percussive)
        features['percussive_energy'] = np.sum(percussive ** 2) / len(percussive)
        
        # Harmonic-to-percussive ratio
        if features['percussive_energy'] > 0:
            features['harmonic_percussive_ratio'] = features['harmonic_energy'] / features['percussive_energy']
        else:
            features['harmonic_percussive_ratio'] = 0
        
        return features
    
    def extract_chroma_features(self, audio: np.ndarray, sr: int) -> Dict:
        """
        Extract chroma features
        
        Args:
            audio: Audio waveform
            sr: Sample rate
            
        Returns:
            Dictionary of chroma features
        """
        features = {}
        
        # Chroma STFT
        chroma_stft = librosa.feature.chroma_stft(y=audio, sr=sr)
        features['chroma_stft_mean'] = np.mean(chroma_stft)
        features['chroma_stft_std'] = np.std(chroma_stft)
        
        # Chroma CQT
        chroma_cqt = librosa.feature.chroma_cqt(y=audio, sr=sr)
        features['chroma_cqt_mean'] = np.mean(chroma_cqt)
        features['chroma_cqt_std'] = np.std(chroma_cqt)
        
        return features
    
    def extract_zcr_features(self, audio: np.ndarray) -> Dict:
        """
        Extract zero crossing rate features
        
        Args:
            audio: Audio waveform
            
        Returns:
            Dictionary of ZCR features
        """
        zcr = librosa.feature.zero_crossing_rate(audio)[0]
        
        features = {
            'zcr_mean': np.mean(zcr),
            'zcr_std': np.std(zcr),
            'zcr_max': np.max(zcr),
            'zcr_min': np.min(zcr)
        }
        
        return features
    
    def extract_features_from_directory(self, 
                                       directory: str,
                                       label_from_filename: bool = True,
                                       file_pattern: str = "*.wav") -> pd.DataFrame:
        """
        Extract features from all audio files in a directory
        
        Args:
            directory: Directory containing audio files
            label_from_filename: Whether to extract label from filename
            file_pattern: File pattern to match
            
        Returns:
            DataFrame with features for all files
        """
        directory = Path(directory)
        audio_files = list(directory.glob(file_pattern))
        
        if len(audio_files) == 0:
            raise ValueError(f"No audio files found in {directory} matching {file_pattern}")
        
        all_features = []
        
        for audio_file in audio_files:
            try:
                features = self.extract_all_features(str(audio_file))
                features['filename'] = audio_file.name
                
                # Extract label from filename if requested
                if label_from_filename:
                    # Assume format: label_xxx.wav or xxx_label.wav
                    parts = audio_file.stem.split('_')
                    if len(parts) > 0:
                        # Try to find label (real/fake, authentic/tampered, etc.)
                        for part in parts:
                            if part.lower() in ['real', 'fake', 'authentic', 'tampered', 'deepfake', 'genuine']:
                                features['label'] = part.lower()
                                break
                
                all_features.append(features)
                
            except Exception as e:
                print(f"Error processing {audio_file}: {e}")
                continue
        
        df = pd.DataFrame(all_features)
        
        if self.logger:
            self.logger.log_event("batch_features_extracted", {
                "directory": str(directory),
                "files_processed": len(all_features),
                "total_files": len(audio_files)
            })
        
        return df
    
    def get_feature_names(self) -> List[str]:
        """Get list of all feature names that can be extracted"""
        # Create dummy audio to extract feature names
        dummy_audio = np.random.randn(self.sample_rate)
        features = self.extract_all_features_from_array(dummy_audio, self.sample_rate)
        return list(features.keys())
    
    def extract_all_features_from_array(self, audio: np.ndarray, sr: int) -> Dict:
        """
        Extract all features from audio array (not file)
        
        Args:
            audio: Audio waveform
            sr: Sample rate
            
        Returns:
            Dictionary of features
        """
        features = {}
        features.update(self.extract_mfcc_features(audio, sr))
        features.update(self.extract_spectral_features(audio, sr))
        features.update(self.extract_temporal_features(audio, sr))
        features.update(self.extract_harmonic_percussive_features(audio, sr))
        features.update(self.extract_chroma_features(audio, sr))
        features.update(self.extract_zcr_features(audio))
        features['duration'] = len(audio) / sr
        features['sample_rate'] = sr
        
        return features

