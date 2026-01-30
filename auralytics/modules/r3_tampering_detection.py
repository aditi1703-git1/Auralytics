"""
R3 - Edited Timeline & Tampering Detection Module

Submodules:
- R3.1: Timeline Visualization
- R3.2: Timecode Marking
- R3.3: Confidence Mapping

Outputs:
- Graph of timeline with red (fake) and green (real) segments
- Structured JSON of tampered timestamps and confidence scores
"""

import numpy as np
from pathlib import Path
from typing import Dict, Any, Optional, List, Tuple
from datetime import datetime
import json
import pickle
import pandas as pd

import sys
sys.path.append(str(Path(__file__).parent.parent))

from utils.audio_utils import AudioProcessor
from utils.visualization_utils import ForensicVisualizer
from utils.logging_utils import AuralyticsLogger
from config import TAMPERING_DETECTION_CONFIG, GRAPHS_DIR

# Layer 1 integration
try:
    from layer1.feature_extractor import FeatureExtractor
    from layer1.model_registry import ModelRegistry
    LAYER1_AVAILABLE = True
except ImportError:
    LAYER1_AVAILABLE = False


class TamperingDetectionModule:
    """
    R3: Tampering Detection Module
    
    Detects audio tampering, splicing, and AI-generated content
    """
    
    def __init__(self, logger: Optional[AuralyticsLogger] = None, use_ml_model: bool = True):
        """
        Initialize Tampering Detection Module

        Args:
            logger: Logger instance
            use_ml_model: Whether to use Layer 1 trained ML model for detection
        """
        self.logger = logger or AuralyticsLogger("R3_TamperingDetection")
        self.audio_processor = AudioProcessor()
        self.visualizer = ForensicVisualizer(output_dir=str(GRAPHS_DIR))
        self.config = TAMPERING_DETECTION_CONFIG

        # Layer 1 ML model integration
        self.use_ml_model = use_ml_model and LAYER1_AVAILABLE
        self.ml_model = None
        self.feature_extractor = None
        self.model_metadata = None

        if self.use_ml_model:
            self._load_ml_model()

        self.logger.info(f"R3: Tampering Detection Module initialized (ML model: {self.use_ml_model})")

    def _load_ml_model(self):
        """Load trained ML model from Layer 1 registry"""
        try:
            registry = ModelRegistry(registry_dir="models", logger=self.logger)

            # Try to get the best model
            try:
                self.ml_model, self.model_metadata = registry.get_best_model(
                    model_name="auralytics_detector",
                    metric="val_f1"
                )
                self.logger.info(f"Loaded ML model: {self.model_metadata['model_id']}")
            except ValueError:
                # Fallback to latest model
                try:
                    self.ml_model, self.model_metadata = registry.get_latest_model("auralytics_detector")
                    self.logger.info(f"Loaded latest ML model: {self.model_metadata['model_id']}")
                except ValueError:
                    self.logger.warning("No trained ML model found. Using rule-based detection only.")
                    self.use_ml_model = False
                    return

            # Initialize feature extractor
            self.feature_extractor = FeatureExtractor(logger=self.logger)

        except Exception as e:
            self.logger.warning(f"Failed to load ML model: {e}. Using rule-based detection only.")
            self.use_ml_model = False

    def analyze_spectral_continuity(self, audio: np.ndarray, sample_rate: int) -> np.ndarray:
        """
        Analyze spectral continuity to detect edits
        
        Args:
            audio: Audio waveform
            sample_rate: Sample rate
            
        Returns:
            Array of continuity scores (0-1, higher = more continuous)
        """
        self.logger.info("Analyzing spectral continuity")
        
        # Extract spectral features
        features = self.audio_processor.extract_spectral_features(audio)
        
        # Calculate frame-to-frame differences
        spectral_centroid = features["spectral_centroid"]
        spectral_rolloff = features["spectral_rolloff"]
        zcr = features["zero_crossing_rate"]
        
        # Compute differences between consecutive frames
        centroid_diff = np.abs(np.diff(spectral_centroid))
        rolloff_diff = np.abs(np.diff(spectral_rolloff))
        zcr_diff = np.abs(np.diff(zcr))
        
        # Normalize differences
        centroid_diff_norm = centroid_diff / (np.max(centroid_diff) + 1e-6)
        rolloff_diff_norm = rolloff_diff / (np.max(rolloff_diff) + 1e-6)
        zcr_diff_norm = zcr_diff / (np.max(zcr_diff) + 1e-6)
        
        # Combined discontinuity score (high = discontinuous = possible edit)
        discontinuity = (centroid_diff_norm + rolloff_diff_norm + zcr_diff_norm) / 3
        
        # Convert to continuity score (high = continuous = authentic)
        continuity = 1 - discontinuity
        
        # Pad to match original length
        continuity = np.concatenate([[continuity[0]], continuity])
        
        return continuity
    
    def detect_noise_inconsistencies(self, audio: np.ndarray, sample_rate: int) -> np.ndarray:
        """
        Detect inconsistencies in background noise (indicates splicing)
        
        Args:
            audio: Audio waveform
            sample_rate: Sample rate
            
        Returns:
            Array of noise consistency scores (0-1)
        """
        self.logger.info("Detecting noise inconsistencies")
        
        # Segment audio
        window_size = int(self.config["window_size_ms"] * sample_rate / 1000)
        hop_size = int(window_size * (1 - self.config["overlap_ratio"]))
        
        # Calculate noise floor for each segment
        noise_floors = []
        
        for i in range(0, len(audio) - window_size, hop_size):
            segment = audio[i:i + window_size]
            
            # Estimate noise floor (bottom 20% of energy)
            frame_energy = segment ** 2
            noise_floor = np.percentile(frame_energy, 20)
            noise_floors.append(noise_floor)
        
        noise_floors = np.array(noise_floors)
        
        # Calculate consistency (low variance = consistent = authentic)
        if len(noise_floors) > 1:
            # Moving window variance
            window = 5
            variances = []
            
            for i in range(len(noise_floors)):
                start = max(0, i - window // 2)
                end = min(len(noise_floors), i + window // 2 + 1)
                local_var = np.var(noise_floors[start:end])
                variances.append(local_var)
            
            variances = np.array(variances)
            
            # Normalize (high variance = inconsistent = tampered)
            if np.max(variances) > 0:
                inconsistency = variances / np.max(variances)
            else:
                inconsistency = np.zeros_like(variances)
            
            consistency = 1 - inconsistency
        else:
            consistency = np.ones(len(noise_floors))
        
        return consistency
    
    def detect_ai_artifacts(self, audio: np.ndarray, sample_rate: int) -> np.ndarray:
        """
        Detect AI-generated audio artifacts
        
        Args:
            audio: Audio waveform
            sample_rate: Sample rate
            
        Returns:
            Array of authenticity scores (0-1, higher = more authentic)
        """
        self.logger.info("Detecting AI artifacts")
        
        # AI-generated audio often has:
        # 1. Unnatural harmonic structure
        # 2. Consistent spectral patterns
        # 3. Lack of micro-variations
        
        window_size = int(self.config["window_size_ms"] * sample_rate / 1000)
        hop_size = int(window_size * (1 - self.config["overlap_ratio"]))
        
        authenticity_scores = []
        
        for i in range(0, len(audio) - window_size, hop_size):
            segment = audio[i:i + window_size]
            
            # Check for unnatural consistency
            segment_var = np.var(segment)
            
            # Natural speech has moderate variance
            # Too low = AI, too high = noise
            if 0.001 < segment_var < 0.1:
                authenticity = 1.0
            elif segment_var <= 0.001:
                authenticity = 0.3  # Too consistent, likely AI
            else:
                authenticity = 0.7  # High variance, possibly noise
            
            authenticity_scores.append(authenticity)
        
        return np.array(authenticity_scores)

    def detect_with_ml_model(self, audio: np.ndarray, sample_rate: int) -> np.ndarray:
        """
        Use Layer 1 trained ML model for tampering detection

        Args:
            audio: Audio waveform
            sample_rate: Sample rate

        Returns:
            Array of authenticity scores (0-1, higher = more authentic)
        """
        if not self.use_ml_model or self.ml_model is None:
            # Fallback to rule-based
            return np.ones(100) * 0.5

        self.logger.info("Using ML model for tampering detection")

        window_size = int(self.config["window_size_ms"] * sample_rate / 1000)
        hop_size = int(window_size * (1 - self.config["overlap_ratio"]))

        ml_scores = []

        for i in range(0, len(audio) - window_size, hop_size):
            segment = audio[i:i + window_size]

            try:
                # Extract features for this segment
                features = self.feature_extractor.extract_all_features_from_array(segment, sample_rate)

                # Convert to DataFrame with correct feature order
                feature_names = self.model_metadata.get('feature_names', [])
                feature_values = [features.get(name, 0) for name in feature_names]
                feature_df = pd.DataFrame([feature_values], columns=feature_names)

                # Get prediction probability
                # Assuming binary classification: 0=authentic, 1=tampered
                proba = self.ml_model.predict_proba(feature_df)[0]

                # Authenticity score = probability of being authentic
                authenticity = proba[0] if len(proba) > 1 else 0.5
                ml_scores.append(authenticity)

            except Exception as e:
                self.logger.warning(f"ML prediction failed for segment: {e}")
                ml_scores.append(0.5)  # Neutral score on error

        return np.array(ml_scores)

    def segment_timeline(self, audio: np.ndarray, sample_rate: int,
                        continuity_scores: np.ndarray,
                        noise_consistency: np.ndarray,
                        ai_authenticity: np.ndarray,
                        ml_scores: Optional[np.ndarray] = None) -> List[Dict[str, Any]]:
        """
        R3.2: Create timeline segments with tamper detection

        Args:
            audio: Audio waveform
            sample_rate: Sample rate
            continuity_scores: Spectral continuity scores
            noise_consistency: Noise consistency scores
            ai_authenticity: AI authenticity scores
            ml_scores: ML model authenticity scores (optional)

        Returns:
            List of timeline segments
        """
        self.logger.info("Segmenting timeline (R3.2)")
        
        duration = len(audio) / sample_rate
        window_size = int(self.config["window_size_ms"] * sample_rate / 1000)
        hop_size = int(window_size * (1 - self.config["overlap_ratio"]))
        
        # Ensure all scores have same length
        score_arrays = [continuity_scores, noise_consistency, ai_authenticity]
        if ml_scores is not None:
            score_arrays.append(ml_scores)

        min_len = min(len(s) for s in score_arrays)

        # Resample continuity_scores to match other scores
        if len(continuity_scores) != min_len:
            indices = np.linspace(0, len(continuity_scores) - 1, min_len).astype(int)
            continuity_scores = continuity_scores[indices]

        segments = []

        for i in range(min_len):
            start_sample = i * hop_size
            end_sample = min(start_sample + window_size, len(audio))

            start_time = start_sample / sample_rate
            end_time = end_sample / sample_rate

            # Combined confidence score (weighted average)
            if ml_scores is not None:
                # Give ML model higher weight if available
                confidence = (
                    0.5 * ml_scores[i] +
                    0.2 * continuity_scores[i] +
                    0.15 * noise_consistency[i] +
                    0.15 * ai_authenticity[i]
                )
            else:
                confidence = (
                    0.4 * continuity_scores[i] +
                    0.3 * noise_consistency[i] +
                0.3 * ai_authenticity[i]
            )
            
            # Classify segment
            if confidence >= self.config["confidence_threshold"]:
                label = "authentic"
            else:
                label = "tampered"
            
            segment_details = {
                "spectral_continuity": round(float(continuity_scores[i]), 3),
                "noise_consistency": round(float(noise_consistency[i]), 3),
                "ai_authenticity": round(float(ai_authenticity[i]), 3)
            }

            if ml_scores is not None:
                segment_details["ml_authenticity"] = round(float(ml_scores[i]), 3)

            segments.append({
                "start": round(start_time, 3),
                "end": round(end_time, 3),
                "confidence": round(float(confidence), 3),
                "label": label,
                "details": segment_details
            })
        
        self.logger.info(f"Created {len(segments)} timeline segments")
        
        return segments
    
    def create_confidence_map(self, segments: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        R3.3: Create confidence mapping
        
        Args:
            segments: Timeline segments
            
        Returns:
            Confidence map data
        """
        self.logger.info("Creating confidence map (R3.3)")
        
        time_points = []
        confidence_scores = []
        
        for segment in segments:
            mid_time = (segment["start"] + segment["end"]) / 2
            time_points.append(mid_time)
            confidence_scores.append(segment["confidence"])
        
        confidence_map = {
            "time_points": time_points,
            "confidence_scores": confidence_scores,
            "mean_confidence": float(np.mean(confidence_scores)),
            "min_confidence": float(np.min(confidence_scores)),
            "max_confidence": float(np.max(confidence_scores)),
            "std_confidence": float(np.std(confidence_scores))
        }
        
        return confidence_map
    
    def visualize_timeline(self, audio: np.ndarray, sample_rate: int,
                          segments: List[Dict[str, Any]], case_id: Optional[str] = None) -> str:
        """
        R3.1: Create timeline visualization

        Args:
            audio: Audio waveform
            sample_rate: Sample rate
            segments: Timeline segments
            case_id: Case ID for naming the graph file (optional)

        Returns:
            Path to saved visualization
        """
        self.logger.info("Creating timeline visualization (R3.1)")

        # ✅ Use case_id in filename if provided, otherwise use timestamp
        if case_id:
            graph_filename = f"{case_id}_tampering_timeline.png"
        else:
            graph_filename = f"tampering_timeline_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"

        graph_path = GRAPHS_DIR / graph_filename

        self.visualizer.plot_tampering_timeline(
            audio=audio,
            sr=sample_rate,
            tampering_segments=segments,
            save_path=str(graph_path)
        )

        # Also create confidence map visualization
        if case_id:
            confidence_map_filename = f"{case_id}_confidence_map.png"
        else:
            confidence_map_filename = f"confidence_map_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"

        confidence_map_path = GRAPHS_DIR / confidence_map_filename

        time_points = [(s["start"] + s["end"]) / 2 for s in segments]
        confidence_scores = [s["confidence"] for s in segments]

        self.visualizer.plot_confidence_map(
            time_points=np.array(time_points),
            confidence_scores=np.array(confidence_scores),
            save_path=str(confidence_map_path)
        )

        return str(graph_path)
    
    def detect_tampering(self, audio: np.ndarray, sample_rate: int, case_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Main tampering detection method

        Args:
            audio: Audio waveform
            sample_rate: Sample rate
            case_id: Case ID for naming output files (optional)

        Returns:
            Complete tampering detection results
        """
        self.logger.info("Starting tampering detection")

        # Analyze different aspects
        continuity_scores = self.analyze_spectral_continuity(audio, sample_rate)
        noise_consistency = self.detect_noise_inconsistencies(audio, sample_rate)
        ai_authenticity = self.detect_ai_artifacts(audio, sample_rate)

        # Use ML model if available
        if self.use_ml_model:
            ml_scores = self.detect_with_ml_model(audio, sample_rate)
            self.logger.info(f"ML model detection complete (mean score: {np.mean(ml_scores):.3f})")
        else:
            ml_scores = None

        # Create timeline segments
        segments = self.segment_timeline(
            audio, sample_rate,
            continuity_scores, noise_consistency, ai_authenticity,
            ml_scores
        )

        # Create confidence map
        confidence_map = self.create_confidence_map(segments)

        # Visualize timeline (✅ pass case_id for proper filename)
        visualization_path = self.visualize_timeline(audio, sample_rate, segments, case_id=case_id)
        
        # Calculate overall statistics
        tampered_segments = [s for s in segments if s["label"] == "tampered"]
        authentic_segments = [s for s in segments if s["label"] == "authentic"]
        
        tampered_duration = sum(s["end"] - s["start"] for s in tampered_segments)
        total_duration = len(audio) / sample_rate
        tampered_percentage = (tampered_duration / total_duration) * 100
        
        # Overall verdict
        if tampered_percentage > 50:
            verdict = "HEAVILY_TAMPERED"
        elif tampered_percentage > 20:
            verdict = "PARTIALLY_TAMPERED"
        elif tampered_percentage > 5:
            verdict = "MINOR_TAMPERING_DETECTED"
        else:
            verdict = "AUTHENTIC"
        
        # Compile results
        results = {
            "module": "R3_TamperingDetection",
            "timestamp": datetime.now().isoformat(),
            "verdict": verdict,
            "overall_confidence": confidence_map["mean_confidence"],
            "tampered_percentage": round(tampered_percentage, 2),
            "segments": segments,
            "segment_count": len(segments),
            "tampered_segment_count": len(tampered_segments),
            "authentic_segment_count": len(authentic_segments),
            "confidence_map": confidence_map,
            "visualization_path": visualization_path,
            "analysis_details": {
                "spectral_continuity_mean": float(np.mean(continuity_scores)),
                "noise_consistency_mean": float(np.mean(noise_consistency)),
                "ai_authenticity_mean": float(np.mean(ai_authenticity))
            }
        }
        
        self.logger.info(f"Tampering detection completed: {verdict}")
        
        return results
    
    def get_output(self) -> Dict[str, Any]:
        """
        Get module output
        
        Returns:
            Module output dictionary
        """
        return {
            "module": "R3_TamperingDetection",
            "status": "ready"
        }

