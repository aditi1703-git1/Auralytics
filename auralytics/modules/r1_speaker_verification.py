"""
R1 - Speaker Identity Verification Module

Submodules:
- R1.1: Input of Live Untampered Audio (reference)
- R1.2: Input of Collected Audio Evidence
- R1.3: Mimicry Identification
  - R1.3.1: Specific Feature Extraction
  - R1.3.2: Voice Comparison

Outputs:
- Confidence score of speaker match
- Mimicry or clone detection flags
- Visual/audio comparison metrics
"""

import numpy as np
from pathlib import Path
from typing import Dict, Any, Optional, Tuple
from datetime import datetime
import librosa
from scipy.spatial.distance import cosine
from scipy.stats import pearsonr

import sys
sys.path.append(str(Path(__file__).parent.parent))

from utils.audio_utils import AudioProcessor
from utils.visualization_utils import ForensicVisualizer
from utils.logging_utils import AuralyticsLogger
from config import SPEAKER_VERIFICATION_CONFIG, GRAPHS_DIR


class SpeakerVerificationModule:
    """
    R1: Speaker Identity Verification Module
    
    Verifies speaker identity, detects mimicry, and compares voice characteristics
    """
    
    def __init__(self, logger: Optional[AuralyticsLogger] = None):
        """
        Initialize Speaker Verification Module
        
        Args:
            logger: Logger instance
        """
        self.logger = logger or AuralyticsLogger("R1_SpeakerVerification")
        self.audio_processor = AudioProcessor()
        self.visualizer = ForensicVisualizer(output_dir=str(GRAPHS_DIR))
        
        self.config = SPEAKER_VERIFICATION_CONFIG
        
        self.logger.info("R1: Speaker Verification Module initialized")
    
    def extract_voice_features(self, audio: np.ndarray, sample_rate: int) -> Dict[str, np.ndarray]:
        """
        R1.3.1: Extract specific voice features for comparison
        
        Args:
            audio: Audio waveform
            sample_rate: Sample rate
            
        Returns:
            Dictionary of voice features
        """
        self.logger.info("Extracting voice features (R1.3.1)")
        
        features = {}
        
        # MFCC features (voice fingerprint)
        mfcc = self.audio_processor.extract_mfcc(
            audio, 
            n_mfcc=self.config["feature_extraction"]["n_mfcc"]
        )
        features["mfcc"] = mfcc
        
        # Pitch/F0 (fundamental frequency)
        f0 = librosa.yin(
            audio, 
            fmin=librosa.note_to_hz('C2'),
            fmax=librosa.note_to_hz('C7'),
            sr=sample_rate
        )
        features["pitch"] = f0
        
        # Formants approximation using spectral peaks
        spectral_centroid = librosa.feature.spectral_centroid(y=audio, sr=sample_rate)[0]
        features["spectral_centroid"] = spectral_centroid
        
        # Energy/intensity
        rms = librosa.feature.rms(y=audio)[0]
        features["energy"] = rms
        
        # Zero crossing rate (voice quality indicator)
        zcr = librosa.feature.zero_crossing_rate(audio)[0]
        features["zcr"] = zcr
        
        # Chroma features (harmonic content)
        chroma = librosa.feature.chroma_stft(y=audio, sr=sample_rate)
        features["chroma"] = chroma
        
        self.logger.info(f"Extracted {len(features)} feature types")
        
        return features
    
    def compare_voices(self, reference_features: Dict[str, np.ndarray], 
                      evidence_features: Dict[str, np.ndarray]) -> Dict[str, Any]:
        """
        R1.3.2: Compare voice features between reference and evidence
        
        Args:
            reference_features: Features from reference audio
            evidence_features: Features from evidence audio
            
        Returns:
            Comparison results with similarity scores
        """
        self.logger.info("Comparing voice features (R1.3.2)")
        
        similarities = {}
        
        # Compare MFCC (most important for speaker identification)
        ref_mfcc_mean = np.mean(reference_features["mfcc"], axis=1)
        ev_mfcc_mean = np.mean(evidence_features["mfcc"], axis=1)
        
        # Cosine similarity
        mfcc_similarity = 1 - cosine(ref_mfcc_mean, ev_mfcc_mean)
        similarities["mfcc_similarity"] = float(mfcc_similarity)
        
        # Pitch comparison
        ref_pitch_mean = np.nanmean(reference_features["pitch"])
        ev_pitch_mean = np.nanmean(evidence_features["pitch"])
        
        if not (np.isnan(ref_pitch_mean) or np.isnan(ev_pitch_mean)):
            pitch_diff = abs(ref_pitch_mean - ev_pitch_mean)
            # Normalize to 0-1 scale (assuming max difference of 100 Hz)
            pitch_similarity = max(0, 1 - (pitch_diff / 100))
            similarities["pitch_similarity"] = float(pitch_similarity)
        else:
            similarities["pitch_similarity"] = 0.5  # Uncertain
        
        # Spectral centroid comparison
        ref_sc_mean = np.mean(reference_features["spectral_centroid"])
        ev_sc_mean = np.mean(evidence_features["spectral_centroid"])
        sc_diff = abs(ref_sc_mean - ev_sc_mean)
        sc_similarity = max(0, 1 - (sc_diff / 1000))  # Normalize
        similarities["spectral_similarity"] = float(sc_similarity)
        
        # Energy pattern correlation
        min_len = min(len(reference_features["energy"]), len(evidence_features["energy"]))
        if min_len > 1:
            energy_corr, _ = pearsonr(
                reference_features["energy"][:min_len],
                evidence_features["energy"][:min_len]
            )
            similarities["energy_correlation"] = float(energy_corr)
        else:
            similarities["energy_correlation"] = 0.0
        
        # Overall similarity (weighted average)
        weights = {
            "mfcc_similarity": 0.5,  # Most important
            "pitch_similarity": 0.2,
            "spectral_similarity": 0.15,
            "energy_correlation": 0.15
        }
        
        overall_similarity = sum(
            similarities.get(k, 0) * v for k, v in weights.items()
        )
        
        similarities["overall_similarity"] = float(overall_similarity)
        
        self.logger.info(f"Overall similarity: {overall_similarity:.2%}")
        
        return similarities
    
    def detect_mimicry(self, similarity_scores: Dict[str, float], 
                      reference_features: Dict[str, np.ndarray],
                      evidence_features: Dict[str, np.ndarray]) -> Dict[str, Any]:
        """
        R1.3: Detect voice mimicry or AI-generated speech
        
        Args:
            similarity_scores: Similarity scores from comparison
            reference_features: Reference voice features
            evidence_features: Evidence voice features
            
        Returns:
            Mimicry detection results
        """
        self.logger.info("Detecting mimicry (R1.3)")
        
        mimicry_indicators = {}
        
        # Check for suspicious similarity patterns
        # Real speakers have consistent micro-variations
        # Mimics/AI often have unnatural consistency or inconsistency
        
        # Variance analysis
        ref_mfcc_var = np.var(reference_features["mfcc"], axis=1)
        ev_mfcc_var = np.var(evidence_features["mfcc"], axis=1)
        
        variance_similarity = 1 - cosine(ref_mfcc_var, ev_mfcc_var)
        mimicry_indicators["variance_match"] = float(variance_similarity)
        
        # Pitch stability (AI voices often have unnatural stability)
        ev_pitch_std = np.nanstd(evidence_features["pitch"])
        natural_pitch_std_range = (5, 30)  # Hz, typical for natural speech
        
        if ev_pitch_std < natural_pitch_std_range[0]:
            mimicry_indicators["pitch_too_stable"] = True
            mimicry_indicators["pitch_stability_score"] = 0.3
        elif ev_pitch_std > natural_pitch_std_range[1]:
            mimicry_indicators["pitch_too_unstable"] = True
            mimicry_indicators["pitch_stability_score"] = 0.5
        else:
            mimicry_indicators["pitch_too_stable"] = False
            mimicry_indicators["pitch_too_unstable"] = False
            mimicry_indicators["pitch_stability_score"] = 1.0
        
        # Spectral consistency (AI often has artifacts)
        ev_chroma_var = np.var(evidence_features["chroma"], axis=1)
        chroma_consistency = np.mean(ev_chroma_var)
        
        # High variance might indicate synthesis artifacts
        if chroma_consistency > 0.1:
            mimicry_indicators["spectral_artifacts"] = True
        else:
            mimicry_indicators["spectral_artifacts"] = False
        
        # Overall mimicry likelihood
        overall_sim = similarity_scores["overall_similarity"]
        
        if overall_sim > self.config["similarity_threshold"]:
            # High similarity - likely same speaker
            mimicry_likelihood = 0.0
            verdict = "AUTHENTIC_SPEAKER"
        elif overall_sim > self.config["mimicry_threshold"]:
            # Moderate similarity - possible mimicry
            mimicry_likelihood = 0.5
            verdict = "POSSIBLE_MIMICRY"
        else:
            # Low similarity - different speaker
            mimicry_likelihood = 0.0
            verdict = "DIFFERENT_SPEAKER"
        
        # Adjust based on indicators
        if mimicry_indicators.get("pitch_too_stable") or mimicry_indicators.get("spectral_artifacts"):
            mimicry_likelihood = min(1.0, mimicry_likelihood + 0.3)
            if verdict == "AUTHENTIC_SPEAKER":
                verdict = "POSSIBLE_AI_SYNTHESIS"
        
        mimicry_indicators["mimicry_likelihood"] = float(mimicry_likelihood)
        mimicry_indicators["verdict"] = verdict
        
        self.logger.info(f"Mimicry detection verdict: {verdict}")
        
        return mimicry_indicators
    
    def verify_speaker(self, reference_audio_path: str, evidence_audio: np.ndarray,
                      sample_rate: int) -> Dict[str, Any]:
        """
        Complete speaker verification workflow
        
        Args:
            reference_audio_path: Path to reference audio (R1.1)
            evidence_audio: Evidence audio waveform (R1.2)
            sample_rate: Sample rate
            
        Returns:
            Complete verification results
        """
        self.logger.info("Starting speaker verification")
        
        # R1.1: Load reference audio
        ref_audio, ref_sr = self.audio_processor.load_audio(reference_audio_path)
        
        # R1.3.1: Extract features
        ref_features = self.extract_voice_features(ref_audio, ref_sr)
        ev_features = self.extract_voice_features(evidence_audio, sample_rate)
        
        # R1.3.2: Compare voices
        similarity_scores = self.compare_voices(ref_features, ev_features)
        
        # R1.3: Detect mimicry
        mimicry_results = self.detect_mimicry(similarity_scores, ref_features, ev_features)
        
        # Generate visualization
        graph_path = GRAPHS_DIR / f"speaker_comparison_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        self.visualizer.plot_speaker_comparison(
            reference_features=ref_features["mfcc"],
            evidence_features=ev_features["mfcc"],
            similarity_score=similarity_scores["overall_similarity"],
            save_path=str(graph_path)
        )
        
        # Compile results
        results = {
            "module": "R1_SpeakerVerification",
            "timestamp": datetime.now().isoformat(),
            "reference_audio": reference_audio_path,
            "similarity_score": similarity_scores["overall_similarity"],
            "similarity_breakdown": similarity_scores,
            "mimicry_detection": mimicry_results,
            "verdict": mimicry_results["verdict"],
            "confidence": 1.0 - mimicry_results["mimicry_likelihood"],
            "visualization_path": str(graph_path)
        }
        
        self.logger.info("Speaker verification completed")
        
        return results
    
    def analyze_voice(self, audio: np.ndarray, sample_rate: int) -> Dict[str, Any]:
        """
        Analyze voice characteristics without reference
        
        Args:
            audio: Audio waveform
            sample_rate: Sample rate
            
        Returns:
            Voice analysis results
        """
        self.logger.info("Analyzing voice characteristics")
        
        # Extract features
        features = self.extract_voice_features(audio, sample_rate)
        
        # Analyze characteristics
        pitch_mean = np.nanmean(features["pitch"])
        pitch_std = np.nanstd(features["pitch"])
        
        results = {
            "module": "R1_SpeakerVerification",
            "timestamp": datetime.now().isoformat(),
            "mode": "analysis_only",
            "voice_characteristics": {
                "average_pitch_hz": float(pitch_mean) if not np.isnan(pitch_mean) else None,
                "pitch_variation_hz": float(pitch_std) if not np.isnan(pitch_std) else None,
                "spectral_centroid_mean": float(np.mean(features["spectral_centroid"])),
                "energy_mean": float(np.mean(features["energy"])),
                "voice_activity_ratio": float(np.mean(features["energy"] > 0.01))
            },
            "features_extracted": list(features.keys())
        }
        
        self.logger.info("Voice analysis completed")
        
        return results
    
    def get_output(self) -> Dict[str, Any]:
        """
        Get module output
        
        Returns:
            Module output dictionary
        """
        return {
            "module": "R1_SpeakerVerification",
            "status": "ready"
        }

