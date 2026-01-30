"""
Auralytics Analysis Modules
R1: Speaker Identity Verification
R2: Transcription
R3: Tampering Detection
R4: Forensic Report Generation
"""

from .r1_speaker_verification import SpeakerVerificationModule
from .r2_transcription import TranscriptionModule
from .r3_tampering_detection import TamperingDetectionModule
from .r4_report_generator import ReportGeneratorModule

__all__ = [
    "SpeakerVerificationModule",
    "TranscriptionModule",
    "TamperingDetectionModule",
    "ReportGeneratorModule",
]

