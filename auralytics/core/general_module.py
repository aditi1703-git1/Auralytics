"""
General Purpose Module (G)
Central control layer for input/output and data sharing across modules
"""

import numpy as np
from pathlib import Path
from typing import Dict, Any, Optional, Tuple
import json
from datetime import datetime

import sys
sys.path.append(str(Path(__file__).parent.parent))

from utils.audio_utils import AudioProcessor
from utils.logging_utils import AuralyticsLogger


class GeneralModule:
    """
    General Purpose Module (G)
    
    Handles:
    - Audio input (live microphone or uploaded evidence)
    - Preprocessing (denoise, normalize, segment)
    - Metadata extraction and storage
    - Data sharing across all R-modules
    - Data integrity and version tracking
    """
    
    def __init__(self, sample_rate: int = 16000, logger: Optional[AuralyticsLogger] = None):
        """
        Initialize General Module
        
        Args:
            sample_rate: Target sample rate for audio processing
            logger: Logger instance
        """
        self.sample_rate = sample_rate
        self.audio_processor = AudioProcessor(sample_rate=sample_rate)
        self.logger = logger or AuralyticsLogger("GeneralModule")
        
        # Storage for processed data
        self.audio_data = None
        self.metadata = {}
        self.preprocessing_history = []
        
        self.logger.info("General Module initialized")
    
    def load_audio(self, file_path: str) -> Dict[str, Any]:
        """
        Load audio file and extract metadata
        
        Args:
            file_path: Path to audio file
            
        Returns:
            Dictionary containing audio data and metadata
        """
        self.logger.info(f"Loading audio file: {file_path}")
        
        try:
            # Load audio
            audio, sr = self.audio_processor.load_audio(file_path)
            self.audio_data = audio
            
            # Extract metadata
            self.metadata = self.audio_processor.extract_metadata(file_path)
            self.metadata["loaded_timestamp"] = datetime.now().isoformat()
            self.metadata["sample_rate"] = sr
            
            # Calculate audio quality metrics
            snr = self.audio_processor.calculate_snr(audio)
            self.metadata["snr_db"] = snr
            
            self.logger.log_event("audio_loaded", {
                "file": file_path,
                "duration": self.metadata["duration_seconds"],
                "snr_db": snr
            })
            
            return {
                "audio": audio,
                "sample_rate": sr,
                "metadata": self.metadata
            }
            
        except Exception as e:
            self.logger.error(f"Error loading audio: {str(e)}")
            raise
    
    def preprocess(self, denoise: bool = True, normalize: bool = True) -> np.ndarray:
        """
        Preprocess audio (denoise, normalize)
        
        Args:
            denoise: Whether to apply denoising
            normalize: Whether to normalize audio
            
        Returns:
            Preprocessed audio
        """
        if self.audio_data is None:
            raise ValueError("No audio data loaded. Call load_audio() first.")
        
        self.logger.info("Preprocessing audio")
        
        audio = self.audio_data.copy()
        preprocessing_steps = []
        
        # Denoise
        if denoise:
            self.logger.info("Applying denoising")
            audio = self.audio_processor.denoise(audio)
            preprocessing_steps.append("denoise")
        
        # Normalize
        if normalize:
            self.logger.info("Normalizing audio")
            audio = self.audio_processor.normalize(audio)
            preprocessing_steps.append("normalize")
        
        # Update preprocessing history
        self.preprocessing_history.append({
            "timestamp": datetime.now().isoformat(),
            "steps": preprocessing_steps
        })
        
        # Update stored audio
        self.audio_data = audio
        
        self.logger.log_event("audio_preprocessed", {
            "steps": preprocessing_steps
        })
        
        return audio
    
    def segment_audio(self, segment_duration: float = 30.0) -> list:
        """
        Segment audio into chunks
        
        Args:
            segment_duration: Duration of each segment in seconds
            
        Returns:
            List of audio segments
        """
        if self.audio_data is None:
            raise ValueError("No audio data loaded. Call load_audio() first.")
        
        self.logger.info(f"Segmenting audio into {segment_duration}s chunks")
        
        segments = self.audio_processor.segment_audio(self.audio_data, segment_duration)
        
        self.logger.log_event("audio_segmented", {
            "segment_duration": segment_duration,
            "num_segments": len(segments)
        })
        
        return segments
    
    def get_audio_data(self) -> Optional[np.ndarray]:
        """
        Get current audio data
        
        Returns:
            Audio waveform or None
        """
        return self.audio_data
    
    def get_metadata(self) -> Dict[str, Any]:
        """
        Get audio metadata
        
        Returns:
            Metadata dictionary
        """
        return self.metadata
    
    def get_preprocessing_history(self) -> list:
        """
        Get preprocessing history
        
        Returns:
            List of preprocessing operations
        """
        return self.preprocessing_history
    
    def save_processed_audio(self, output_path: str):
        """
        Save processed audio to file
        
        Args:
            output_path: Path to save audio
        """
        if self.audio_data is None:
            raise ValueError("No audio data to save")
        
        self.audio_processor.save_audio(self.audio_data, output_path, self.sample_rate)
        self.logger.info(f"Processed audio saved to {output_path}")
    
    def get_output(self) -> Dict[str, Any]:
        """
        Get module output for sharing with other modules
        
        Returns:
            Dictionary containing all processed data
        """
        return {
            "audio": self.audio_data,
            "sample_rate": self.sample_rate,
            "metadata": self.metadata,
            "preprocessing_history": self.preprocessing_history,
            "timestamp": datetime.now().isoformat()
        }
    
    def export_metadata(self, output_path: str):
        """
        Export metadata to JSON file
        
        Args:
            output_path: Path to save metadata
        """
        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)
        
        export_data = {
            "metadata": self.metadata,
            "preprocessing_history": self.preprocessing_history,
            "export_timestamp": datetime.now().isoformat()
        }
        
        with open(output_file, 'w') as f:
            json.dump(export_data, f, indent=2)
        
        self.logger.info(f"Metadata exported to {output_path}")

