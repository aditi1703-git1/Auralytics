"""
R2 - Transcription Module

Submodules:
- R2.1: Standard Transcription (clean audio)
- R2.2: Noisy Environment Transcription (enhanced ASR)

Outputs:
- Timestamped transcript
- Speech disfluency/stress marker annotations
- Word confidence scores
"""

import numpy as np
from pathlib import Path
from typing import Dict, Any, Optional, List
from datetime import datetime
import json
import os

import sys
sys.path.append(str(Path(__file__).parent.parent))

from utils.audio_utils import AudioProcessor
from utils.logging_utils import AuralyticsLogger
from config import TRANSCRIPTION_CONFIG, TRANSCRIPTS_DIR

# Load environment variables for IBM API
try:
    from dotenv import load_dotenv
    load_dotenv()
    DOTENV_AVAILABLE = True
except ImportError:
    DOTENV_AVAILABLE = False
    print("⚠️  python-dotenv not installed. IBM STT will not be available.")

# IBM Speech-to-Text credentials
IBM_STT_API_KEY = os.getenv("IBM_STT_API_KEY", "")
IBM_STT_URL = os.getenv("IBM_STT_URL", "")


class TranscriptionModule:
    """
    R2: Transcription Module
    
    Converts speech to text with timestamps and confidence scores
    """
    
    def __init__(self, logger: Optional[AuralyticsLogger] = None):
        """
        Initialize Transcription Module

        Args:
            logger: Logger instance
        """
        self.logger = logger or AuralyticsLogger("R2_Transcription")
        self.audio_processor = AudioProcessor()
        self.config = TRANSCRIPTION_CONFIG

        self.logger.info("R2: Transcription Module initialized")

        # Check IBM STT availability
        self.ibm_stt_available = self._check_ibm_stt_availability()

        # Try to import speech recognition library (fallback)
        self.asr_available = self._check_asr_availability()
    
    def _check_ibm_stt_availability(self) -> bool:
        """Check if IBM Speech-to-Text is available"""
        if not IBM_STT_API_KEY or not IBM_STT_URL:
            self.logger.warning("IBM STT credentials not configured")
            return False

        try:
            import requests
            self.logger.info("IBM Speech-to-Text credentials loaded")
            return True
        except ImportError:
            self.logger.warning("requests library not available - IBM STT disabled")
            return False

    def _check_asr_availability(self) -> bool:
        """Check if ASR library is available"""
        try:
            import speech_recognition as sr
            self.logger.info("SpeechRecognition library available")
            return True
        except ImportError:
            self.logger.warning("SpeechRecognition library not available - using mock transcription")
            return False
    
    def transcribe_standard(self, audio: np.ndarray, sample_rate: int) -> Dict[str, Any]:
        """
        R2.1: Standard transcription for clean audio

        Args:
            audio: Audio waveform
            sample_rate: Sample rate

        Returns:
            Transcription results
        """
        self.logger.info("Running standard transcription (R2.1)")

        # Try IBM STT first
        if self.ibm_stt_available:
            return self._transcribe_with_ibm_stt(audio, sample_rate, noisy=False)
        elif self.asr_available:
            return self._transcribe_with_asr(audio, sample_rate, noisy=False)
        else:
            return self._mock_transcription(audio, sample_rate, noisy=False)
    
    def transcribe_noisy(self, audio: np.ndarray, sample_rate: int) -> Dict[str, Any]:
        """
        R2.2: Enhanced transcription for noisy audio

        Args:
            audio: Audio waveform
            sample_rate: Sample rate

        Returns:
            Transcription results
        """
        self.logger.info("Running noisy environment transcription (R2.2)")

        # Apply additional preprocessing for noisy audio
        audio_cleaned = self.audio_processor.denoise(audio)
        audio_normalized = self.audio_processor.normalize(audio_cleaned)

        # Try IBM STT first
        if self.ibm_stt_available:
            return self._transcribe_with_ibm_stt(audio_normalized, sample_rate, noisy=True)
        elif self.asr_available:
            return self._transcribe_with_asr(audio_normalized, sample_rate, noisy=True)
        else:
            return self._mock_transcription(audio_normalized, sample_rate, noisy=True)
    
    def _transcribe_with_ibm_stt(self, audio: np.ndarray, sample_rate: int,
                                 noisy: bool = False) -> Dict[str, Any]:
        """
        Transcribe using IBM Speech-to-Text API

        Args:
            audio: Audio waveform
            sample_rate: Sample rate
            noisy: Whether using noisy mode

        Returns:
            Transcription results
        """
        try:
            import requests
            import soundfile as sf
            import tempfile

            self.logger.info("Transcribing with IBM Speech-to-Text")

            # Save audio to temporary WAV file
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp_file:
                sf.write(tmp_file.name, audio, sample_rate)
                tmp_path = tmp_file.name

            # Read audio file as binary
            with open(tmp_path, 'rb') as audio_file:
                # Call IBM STT API
                response = requests.post(
                    f"{IBM_STT_URL}/v1/recognize",
                    headers={"Content-Type": "audio/wav"},
                    auth=("apikey", IBM_STT_API_KEY),
                    data=audio_file,
                    timeout=60
                )

            # Clean up temp file
            Path(tmp_path).unlink()

            # Parse response
            if response.status_code == 200:
                result = response.json()

                if "results" in result and len(result["results"]) > 0:
                    # Extract transcript
                    transcript = result["results"][0]["alternatives"][0]["transcript"]
                    confidence = result["results"][0]["alternatives"][0].get("confidence", 0.85)

                    # Generate word-level timestamps
                    words = transcript.split()
                    duration = len(audio) / sample_rate
                    word_timestamps = self._generate_word_timestamps(words, duration)

                    self.logger.info(f"IBM STT transcription successful: {len(transcript)} characters")

                    return {
                        "text": transcript,
                        "confidence": confidence,
                        "word_timestamps": word_timestamps,
                        "method": "ibm_speech_to_text",
                        "noisy_mode": noisy
                    }
                else:
                    self.logger.warning("IBM STT returned empty results")
                    return {
                        "text": "[INAUDIBLE]",
                        "confidence": 0.0,
                        "word_timestamps": [],
                        "method": "ibm_speech_to_text",
                        "noisy_mode": noisy
                    }
            else:
                self.logger.error(f"IBM STT API error {response.status_code}: {response.text[:200]}")
                # Fallback to ASR or mock
                if self.asr_available:
                    return self._transcribe_with_asr(audio, sample_rate, noisy)
                else:
                    return self._mock_transcription(audio, sample_rate, noisy)

        except Exception as e:
            self.logger.error(f"IBM STT transcription failed: {e}")
            # Fallback to ASR or mock
            if self.asr_available:
                return self._transcribe_with_asr(audio, sample_rate, noisy)
            else:
                return self._mock_transcription(audio, sample_rate, noisy)

    def _transcribe_with_asr(self, audio: np.ndarray, sample_rate: int,
                            noisy: bool = False) -> Dict[str, Any]:
        """
        Transcribe using speech recognition library
        
        Args:
            audio: Audio waveform
            sample_rate: Sample rate
            noisy: Whether using noisy mode
            
        Returns:
            Transcription results
        """
        try:
            import speech_recognition as sr
            import soundfile as sf
            import tempfile
            
            # Save audio to temporary file
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp_file:
                sf.write(tmp_file.name, audio, sample_rate)
                tmp_path = tmp_file.name
            
            # Initialize recognizer
            recognizer = sr.Recognizer()
            
            # Adjust for ambient noise if noisy
            if noisy:
                recognizer.energy_threshold = 300
                recognizer.dynamic_energy_threshold = True
            
            # Load audio file
            with sr.AudioFile(tmp_path) as source:
                if noisy:
                    recognizer.adjust_for_ambient_noise(source, duration=0.5)
                audio_data = recognizer.record(source)
            
            # Transcribe using Google Speech Recognition (free)
            try:
                text = recognizer.recognize_google(audio_data, show_all=False)
                confidence = 0.85  # Google API doesn't provide confidence
            except sr.UnknownValueError:
                text = "[INAUDIBLE]"
                confidence = 0.0
            except sr.RequestError as e:
                self.logger.error(f"ASR service error: {e}")
                return self._mock_transcription(audio, sample_rate, noisy)
            
            # Clean up temp file
            Path(tmp_path).unlink()
            
            # Generate word-level timestamps (approximation)
            words = text.split()
            duration = len(audio) / sample_rate
            word_timestamps = self._generate_word_timestamps(words, duration)
            
            return {
                "text": text,
                "confidence": confidence,
                "word_timestamps": word_timestamps,
                "method": "google_speech_recognition",
                "noisy_mode": noisy
            }
            
        except Exception as e:
            self.logger.error(f"ASR transcription failed: {e}")
            return self._mock_transcription(audio, sample_rate, noisy)
    
    def _mock_transcription(self, audio: np.ndarray, sample_rate: int, 
                           noisy: bool = False) -> Dict[str, Any]:
        """
        Generate mock transcription for demonstration
        
        Args:
            audio: Audio waveform
            sample_rate: Sample rate
            noisy: Whether using noisy mode
            
        Returns:
            Mock transcription results
        """
        self.logger.info("Generating mock transcription")
        
        duration = len(audio) / sample_rate
        
        # Mock transcript based on audio characteristics
        vad = self.audio_processor.detect_voice_activity(audio)
        voice_ratio = np.mean(vad)
        
        if voice_ratio > 0.5:
            mock_text = "This is a mock transcription of the audio evidence. " \
                       "The actual speech content would appear here when a proper ASR model is integrated. " \
                       "Voice activity detected throughout the recording."
            confidence = 0.75
        elif voice_ratio > 0.2:
            mock_text = "Partial voice activity detected. Some speech segments present. " \
                       "Full transcription requires ASR integration."
            confidence = 0.50
        else:
            mock_text = "[LOW VOICE ACTIVITY - POSSIBLE SILENCE OR NOISE]"
            confidence = 0.25
        
        if noisy:
            mock_text += " [NOISY ENVIRONMENT DETECTED]"
            confidence *= 0.8
        
        words = mock_text.split()
        word_timestamps = self._generate_word_timestamps(words, duration)
        
        return {
            "text": mock_text,
            "confidence": confidence,
            "word_timestamps": word_timestamps,
            "method": "mock_transcription",
            "noisy_mode": noisy,
            "voice_activity_ratio": float(voice_ratio)
        }
    
    def _generate_word_timestamps(self, words: List[str], duration: float) -> List[Dict[str, Any]]:
        """
        Generate approximate word-level timestamps
        
        Args:
            words: List of words
            duration: Total audio duration
            
        Returns:
            List of word timestamp dictionaries
        """
        if not words:
            return []
        
        # Distribute words evenly across duration
        time_per_word = duration / len(words)
        
        word_timestamps = []
        for i, word in enumerate(words):
            start_time = i * time_per_word
            end_time = (i + 1) * time_per_word
            
            word_timestamps.append({
                "word": word,
                "start": round(start_time, 2),
                "end": round(end_time, 2),
                "confidence": 0.8 + (np.random.random() * 0.2)  # Mock confidence 0.8-1.0
            })
        
        return word_timestamps
    
    def detect_disfluencies(self, text: str, word_timestamps: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Detect speech disfluencies and stress markers
        
        Args:
            text: Transcribed text
            word_timestamps: Word-level timestamps
            
        Returns:
            List of detected disfluencies
        """
        disfluencies = []
        
        # Common disfluency markers
        disfluency_markers = ["um", "uh", "er", "ah", "like", "you know", "I mean"]
        
        words_lower = text.lower().split()
        
        for i, word in enumerate(words_lower):
            if word in disfluency_markers:
                timestamp_info = word_timestamps[i] if i < len(word_timestamps) else {}
                
                disfluencies.append({
                    "type": "filler",
                    "word": word,
                    "position": i,
                    "timestamp": timestamp_info.get("start", 0)
                })
        
        # Detect repetitions
        for i in range(len(words_lower) - 1):
            if words_lower[i] == words_lower[i + 1]:
                timestamp_info = word_timestamps[i] if i < len(word_timestamps) else {}
                
                disfluencies.append({
                    "type": "repetition",
                    "word": words_lower[i],
                    "position": i,
                    "timestamp": timestamp_info.get("start", 0)
                })
        
        return disfluencies
    
    def transcribe(self, audio: np.ndarray, sample_rate: int, 
                  noisy: bool = False) -> Dict[str, Any]:
        """
        Main transcription method
        
        Args:
            audio: Audio waveform
            sample_rate: Sample rate
            noisy: Whether to use noisy environment mode
            
        Returns:
            Complete transcription results
        """
        self.logger.info(f"Starting transcription (noisy={noisy})")
        
        # Determine audio quality
        snr = self.audio_processor.calculate_snr(audio)
        auto_noisy = snr < self.config["noise_threshold_db"]
        
        if auto_noisy and not noisy:
            self.logger.warning(f"Low SNR detected ({snr:.1f} dB), switching to noisy mode")
            noisy = True
        
        # Transcribe
        if noisy:
            transcription_result = self.transcribe_noisy(audio, sample_rate)
        else:
            transcription_result = self.transcribe_standard(audio, sample_rate)
        
        # Detect disfluencies
        disfluencies = self.detect_disfluencies(
            transcription_result["text"],
            transcription_result["word_timestamps"]
        )
        
        # Save transcript to file
        transcript_path = TRANSCRIPTS_DIR / f"transcript_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        # Compile results
        results = {
            "module": "R2_Transcription",
            "timestamp": datetime.now().isoformat(),
            "text": transcription_result["text"],
            "word_count": len(transcription_result["text"].split()),
            "confidence": transcription_result["confidence"],
            "word_timestamps": transcription_result["word_timestamps"],
            "disfluencies": disfluencies,
            "disfluency_count": len(disfluencies),
            "audio_quality": {
                "snr_db": float(snr),
                "noisy_mode_used": noisy,
                "auto_detected_noisy": auto_noisy
            },
            "method": transcription_result["method"],
            "transcript_file": str(transcript_path)
        }
        
        import numpy as np

        def make_json_safe(data):
            if isinstance(data, dict):
                return {k: make_json_safe(v) for k, v in data.items()}
            elif isinstance(data, list):
                return [make_json_safe(v) for v in data]
            elif isinstance(data, (np.bool_,np.bool8)):
                return bool(data)
            elif isinstance(data,(np.integer, np.int32, np.int64)):
                return int(data)
            elif isinstance(data, (np.floating, np.float32, np.float64)):
                return float(data)
            else:
                return data
        
        safe_results = make_json_safe(results)
                
        # Save to file
        with open(transcript_path, 'w', encoding='utf-8') as f:
            json.dump(safe_results, f, indent=2, ensure_ascii=False)
        
        self.logger.info(f"Transcription completed: {len(results['text'])} characters")
        
        return results
    
    def get_output(self) -> Dict[str, Any]:
        """
        Get module output

        Returns:
            Module output dictionary
        """
        return {
            "module": "R2_Transcription",
            "status": "ready",
            "ibm_stt_available": self.ibm_stt_available,
            "asr_available": self.asr_available
        }

