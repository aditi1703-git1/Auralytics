"""
Auralytics Core Controller
Central orchestrator for all modules (G, R1-R4)
"""

import numpy as np
from pathlib import Path
from typing import Dict, Any, Optional
import json
from datetime import datetime

import sys
sys.path.append(str(Path(__file__).parent.parent))

from core.general_module import GeneralModule
from core.ai_integrations import GraniteAI, RAGRetriever, WatsonxGovernance
from utils.logging_utils import AuralyticsLogger
from config import (
    GRANITE_CONFIG, RAG_CONFIG, WATSONX_GOVERNANCE_CONFIG,
    OUTPUTS_DIR, REPORTS_DIR
)


class AuralyticsCore:
    """
    Central Controller for Auralytics System
    
    Orchestrates data flow between:
    - General Module (G)
    - R1: Speaker Identity Verification
    - R2: Transcription
    - R3: Tampering Detection
    - R4: Forensic Report Generation
    
    Integrates with:
    - IBM Granite (Explainable AI)
    - RAG (Context Retrieval)
    - Watsonx.governance (Audit Trail)
    """
    
    def __init__(self, case_id: Optional[str] = None):
        """
        Initialize Auralytics Core
        
        Args:
            case_id: Unique case identifier
        """
        self.case_id = case_id or f"CASE_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        # Setup logger
        log_file = OUTPUTS_DIR / f"{self.case_id}.log"
        self.logger = AuralyticsLogger("AuralyticsCore", str(log_file))
        
        # Initialize General Module
        self.general_module = GeneralModule(logger=self.logger)
        
        # Initialize AI integrations
        self.granite = GraniteAI(
            api_endpoint=GRANITE_CONFIG["api_endpoint"],
            api_key=GRANITE_CONFIG["api_key"],
            model=GRANITE_CONFIG["model"],
            space_id=GRANITE_CONFIG["space_id"],
            project_id=GRANITE_CONFIG["project_id"],
            enabled=GRANITE_CONFIG["enabled"]
        )
        
        self.rag = RAGRetriever(
            vector_db=RAG_CONFIG["vector_db"],
            collection_name=RAG_CONFIG["collection_name"],
            enabled=RAG_CONFIG["enabled"]
        )
        
        self.governance = WatsonxGovernance(
            api_endpoint=WATSONX_GOVERNANCE_CONFIG["api_endpoint"],
            api_key=WATSONX_GOVERNANCE_CONFIG["api_key"],
            project_id=WATSONX_GOVERNANCE_CONFIG["project_id"],
            enabled=WATSONX_GOVERNANCE_CONFIG["enabled"]
        )
        
        # Module outputs storage
        self.module_outputs = {
            "general": None,
            "r1_speaker_verification": None,
            "r2_transcription": None,
            "r3_tampering_detection": None,
            "r4_report": None
        }
        
        self.logger.info(f"Auralytics Core initialized for case: {self.case_id}")
        self.governance.track_event("system_initialized", {"case_id": self.case_id})
    
    def ingest_audio(self, file_path: str, preprocess: bool = True) -> Dict[str, Any]:
        """
        Ingest audio evidence through General Module
        
        Args:
            file_path: Path to audio file
            preprocess: Whether to preprocess audio
            
        Returns:
            Processed audio data and metadata
        """
        self.logger.info(f"Ingesting audio: {file_path}")
        
        # Load audio
        result = self.general_module.load_audio(file_path)
        
        # Preprocess if requested
        if preprocess:
            self.general_module.preprocess(denoise=True, normalize=True)
        
        # Store general module output
        self.module_outputs["general"] = self.general_module.get_output()
        
        # Track in governance
        self.governance.track_event("audio_ingestion", {
            "file_path": file_path,
            "duration": result["metadata"]["duration_seconds"],
            "preprocessed": preprocess
        })
        
        return result
    
    def run_speaker_verification(self, reference_audio_path: Optional[str] = None) -> Dict[str, Any]:
        """
        Run R1: Speaker Identity Verification module
        
        Args:
            reference_audio_path: Path to reference audio (optional)
            
        Returns:
            Speaker verification results
        """
        # Import here to avoid circular dependency
        from modules.r1_speaker_verification import SpeakerVerificationModule
        
        self.logger.info("Running Speaker Verification (R1)")
        
        # Get audio from general module
        general_output = self.module_outputs["general"]
        if general_output is None:
            raise ValueError("No audio ingested. Call ingest_audio() first.")
        
        # Initialize and run R1
        r1_module = SpeakerVerificationModule(logger=self.logger)
        
        if reference_audio_path:
            result = r1_module.verify_speaker(
                reference_audio_path=reference_audio_path,
                evidence_audio=general_output["audio"],
                sample_rate=general_output["sample_rate"]
            )
        else:
            # Run analysis without reference
            result = r1_module.analyze_voice(
                audio=general_output["audio"],
                sample_rate=general_output["sample_rate"]
            )
        
        # Store output
        self.module_outputs["r1_speaker_verification"] = result
        
        # Track in governance
        self.governance.track_event("speaker_verification", {
            "has_reference": reference_audio_path is not None,
            "similarity_score": result.get("similarity_score", 0)
        })
        
        return result
    
    def run_transcription(self, noisy: bool = False) -> Dict[str, Any]:
        """
        Run R2: Transcription module
        
        Args:
            noisy: Whether to use noisy environment model
            
        Returns:
            Transcription results
        """
        from modules.r2_transcription import TranscriptionModule
        
        self.logger.info("Running Transcription (R2)")
        
        # Get audio from general module
        general_output = self.module_outputs["general"]
        if general_output is None:
            raise ValueError("No audio ingested. Call ingest_audio() first.")
        
        # Initialize and run R2
        r2_module = TranscriptionModule(logger=self.logger)
        result = r2_module.transcribe(
            audio=general_output["audio"],
            sample_rate=general_output["sample_rate"],
            noisy=noisy
        )
        
        # Store output
        self.module_outputs["r2_transcription"] = result
        
        # Track in governance
        self.governance.track_event("transcription", {
            "noisy_mode": noisy,
            "text_length": len(result.get("text", ""))
        })
        
        return result
    
    def run_tampering_detection(self) -> Dict[str, Any]:
        """
        Run R3: Tampering Detection module

        Returns:
            Tampering detection results
        """
        from modules.r3_tampering_detection import TamperingDetectionModule

        self.logger.info("Running Tampering Detection (R3)")

        # Get audio from general module
        general_output = self.module_outputs["general"]
        if general_output is None:
            raise ValueError("No audio ingested. Call ingest_audio() first.")

        # Initialize and run R3 (✅ pass case_id for proper graph naming)
        r3_module = TamperingDetectionModule(logger=self.logger)
        result = r3_module.detect_tampering(
            audio=general_output["audio"],
            sample_rate=general_output["sample_rate"],
            case_id=self.case_id
        )
        
        # Store output
        self.module_outputs["r3_tampering_detection"] = result
        
        # Track in governance
        tampered_segments = len([s for s in result.get("segments", []) if s.get("label") == "tampered"])
        self.governance.track_event("tampering_detection", {
            "tampered_segments": tampered_segments,
            "total_segments": len(result.get("segments", []))
        })
        
        return result
    
    def generate_report(self, output_format: str = "both", skip_ai_explanation: bool = False) -> Dict[str, Any]:
        """
        Run R4: Generate Forensic Report

        Args:
            output_format: "json", "pdf", or "both"
            skip_ai_explanation: Skip AI explanation for faster processing

        Returns:
            Report generation results
        """
        from modules.r4_report_generator import ReportGeneratorModule

        self.logger.info("Generating Forensic Report (R4)")

        # Collect all module outputs
        all_outputs = {
            "case_id": self.case_id,
            "general": self.module_outputs["general"],
            "speaker_verification": self.module_outputs["r1_speaker_verification"],
            "transcription": self.module_outputs["r2_transcription"],
            "tampering_detection": self.module_outputs["r3_tampering_detection"],
            "governance_trail": self.governance.get_audit_trail()
        }

        # Generate AI explanation using Granite (with timeout protection)
        if skip_ai_explanation:
            self.logger.info("Skipping AI explanation (Quick Mode enabled)")
            all_outputs["ai_explanation"] = {
                "status": "skipped",
                "message": "AI explanation skipped for faster processing (Quick Mode)"
            }
        else:
            self.logger.info("Generating AI explanation with IBM Granite...")
            try:
                granite_explanation = self.granite.generate_explanation(all_outputs)
                all_outputs["ai_explanation"] = granite_explanation
                self.logger.info("AI explanation generated successfully")
            except Exception as e:
                self.logger.warning(f"AI explanation generation failed: {str(e)}")
                all_outputs["ai_explanation"] = {
                    "status": "failed",
                    "error": str(e),
                    "message": "AI explanation unavailable - report generated without AI insights"
                }
        
        # Initialize and run R4
        r4_module = ReportGeneratorModule(logger=self.logger)
        result = r4_module.generate_report(
            analysis_results=all_outputs,
            case_id=self.case_id,
            output_format=output_format
        )
        
        # Store output
        self.module_outputs["r4_report"] = result
        
        # Track in governance
        self.governance.track_event("report_generation", {
            "format": output_format,
            "report_path": result.get("json_path", "")
        })
        
        return result
    
    def run_full_analysis(self, audio_path: str, reference_audio_path: Optional[str] = None,
                         output_format: str = "both") -> Dict[str, Any]:
        """
        Run complete forensic analysis pipeline
        
        Args:
            audio_path: Path to evidence audio
            reference_audio_path: Path to reference audio (optional)
            output_format: Report format ("json", "pdf", or "both")
            
        Returns:
            Complete analysis results
        """
        self.logger.info("Starting full forensic analysis pipeline")
        
        # Step 1: Ingest audio
        self.ingest_audio(audio_path, preprocess=True)
        
        # Step 2: Run all analysis modules
        r1_result = self.run_speaker_verification(reference_audio_path)
        r2_result = self.run_transcription(noisy=False)
        r3_result = self.run_tampering_detection()
        
        # Step 3: Generate report
        r4_result = self.generate_report(output_format)
        
        self.logger.info("Full forensic analysis completed")
        
        return {
            "case_id": self.case_id,
            "speaker_verification": r1_result,
            "transcription": r2_result,
            "tampering_detection": r3_result,
            "report": r4_result
        }
    
    def get_case_summary(self) -> Dict[str, Any]:
        """
        Get summary of current case
        
        Returns:
            Case summary dictionary
        """
        return {
            "case_id": self.case_id,
            "timestamp": datetime.now().isoformat(),
            "modules_executed": [k for k, v in self.module_outputs.items() if v is not None],
            "governance_events": len(self.governance.get_audit_trail())
        }

