"""
R4 - Final Forensic Report Generator Module

Aggregates outputs from R1-R3 and generates:
- Human-readable forensic report
- JSON structured data
- PDF report (optional)
- Governance audit trail
- AI reasoning trace
"""

import numpy as np
from pathlib import Path
from typing import Dict, Any, Optional
from datetime import datetime
import json

import sys
sys.path.append(str(Path(__file__).parent.parent))

from utils.logging_utils import AuralyticsLogger
from config import REPORTS_DIR, SYSTEM_METADATA


class ReportGeneratorModule:
    """
    R4: Forensic Report Generator Module
    
    Compiles all analysis results into comprehensive forensic reports
    """
    
    def __init__(self, logger: Optional[AuralyticsLogger] = None):
        """
        Initialize Report Generator Module
        
        Args:
            logger: Logger instance
        """
        self.logger = logger or AuralyticsLogger("R4_ReportGenerator")
        self.logger.info("R4: Report Generator Module initialized")
    
    def compile_executive_summary(self, analysis_results: Dict[str, Any]) -> str:
        """
        Create executive summary of findings
        
        Args:
            analysis_results: All analysis results
            
        Returns:
            Executive summary text
        """
        summary = "EXECUTIVE SUMMARY\n"
        summary += "=" * 80 + "\n\n"
        
        # Case information
        summary += f"Case ID: {analysis_results.get('case_id', 'N/A')}\n"
        summary += f"Analysis Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        summary += f"System: {SYSTEM_METADATA['name']} v{SYSTEM_METADATA['version']}\n\n"
        
        # Audio metadata
        if analysis_results.get("general"):
            metadata = analysis_results["general"].get("metadata", {})
            summary += f"Evidence File: {metadata.get('filename', 'N/A')}\n"
            summary += f"Duration: {metadata.get('duration_seconds', 0):.2f} seconds\n"
            summary += f"Sample Rate: {metadata.get('sample_rate', 'N/A')} Hz\n"
            summary += f"SNR: {metadata.get('snr_db', 'N/A'):.1f} dB\n\n"
        
        # Speaker verification
        if analysis_results.get("speaker_verification"):
            sv = analysis_results["speaker_verification"]
            summary += "SPEAKER VERIFICATION:\n"
            summary += f"  Verdict: {sv.get('verdict', 'N/A')}\n"
            summary += f"  Similarity Score: {sv.get('similarity_score', 0):.1%}\n"
            summary += f"  Confidence: {sv.get('confidence', 0):.1%}\n\n"
        
        # Transcription
        if analysis_results.get("transcription"):
            trans = analysis_results["transcription"]
            summary += "TRANSCRIPTION:\n"
            summary += f"  Word Count: {trans.get('word_count', 0)}\n"
            summary += f"  Confidence: {trans.get('confidence', 0):.1%}\n"
            summary += f"  Disfluencies: {trans.get('disfluency_count', 0)}\n\n"
        
        # Tampering detection
        if analysis_results.get("tampering_detection"):
            td = analysis_results["tampering_detection"]
            summary += "TAMPERING DETECTION:\n"
            summary += f"  Verdict: {td.get('verdict', 'N/A')}\n"
            summary += f"  Overall Confidence: {td.get('overall_confidence', 0):.1%}\n"
            summary += f"  Tampered Percentage: {td.get('tampered_percentage', 0):.1f}%\n"
            summary += f"  Tampered Segments: {td.get('tampered_segment_count', 0)}/{td.get('segment_count', 0)}\n\n"
        
        summary += "=" * 80 + "\n"
        
        return summary
    
    def compile_detailed_findings(self, analysis_results: Dict[str, Any]) -> str:
        """
        Create detailed findings section
        
        Args:
            analysis_results: All analysis results
            
        Returns:
            Detailed findings text
        """
        findings = "\nDETAILED FINDINGS\n"
        findings += "=" * 80 + "\n\n"
        
        # Speaker Verification Details
        if analysis_results.get("speaker_verification"):
            sv = analysis_results["speaker_verification"]
            findings += "1. SPEAKER IDENTITY VERIFICATION (R1)\n"
            findings += "-" * 80 + "\n"
            
            if "similarity_breakdown" in sv:
                findings += "Similarity Breakdown:\n"
                for key, value in sv["similarity_breakdown"].items():
                    findings += f"  - {key}: {value:.1%}\n"
            
            if "mimicry_detection" in sv:
                md = sv["mimicry_detection"]
                findings += f"\nMimicry Detection:\n"
                findings += f"  - Likelihood: {md.get('mimicry_likelihood', 0):.1%}\n"
                findings += f"  - Verdict: {md.get('verdict', 'N/A')}\n"
            
            findings += "\n"
        
        # Transcription Details
        if analysis_results.get("transcription"):
            trans = analysis_results["transcription"]
            findings += "2. TRANSCRIPTION ANALYSIS (R2)\n"
            findings += "-" * 80 + "\n"
            findings += f"Full Transcript:\n\"{trans.get('text', 'N/A')}\"\n\n"
            
            if trans.get("disfluencies"):
                findings += f"Disfluencies Detected ({len(trans['disfluencies'])}):\n"
                for disf in trans["disfluencies"][:10]:  # Show first 10
                    findings += f"  - {disf['type']}: '{disf['word']}' at {disf['timestamp']:.2f}s\n"
                if len(trans["disfluencies"]) > 10:
                    findings += f"  ... and {len(trans['disfluencies']) - 10} more\n"
            
            findings += "\n"
        
        # Tampering Detection Details
        if analysis_results.get("tampering_detection"):
            td = analysis_results["tampering_detection"]
            findings += "3. TAMPERING DETECTION ANALYSIS (R3)\n"
            findings += "-" * 80 + "\n"
            findings += f"Overall Verdict: {td.get('verdict', 'N/A')}\n"
            findings += f"Mean Confidence: {td.get('overall_confidence', 0):.1%}\n\n"
            
            if "analysis_details" in td:
                ad = td["analysis_details"]
                findings += "Analysis Metrics:\n"
                findings += f"  - Spectral Continuity: {ad.get('spectral_continuity_mean', 0):.1%}\n"
                findings += f"  - Noise Consistency: {ad.get('noise_consistency_mean', 0):.1%}\n"
                findings += f"  - AI Authenticity: {ad.get('ai_authenticity_mean', 0):.1%}\n\n"
            
            # Show tampered segments
            tampered_segs = [s for s in td.get("segments", []) if s.get("label") == "tampered"]
            if tampered_segs:
                findings += f"Tampered Segments ({len(tampered_segs)}):\n"
                for seg in tampered_segs[:5]:  # Show first 5
                    findings += f"  - {seg['start']:.2f}s - {seg['end']:.2f}s "
                    findings += f"(confidence: {seg['confidence']:.1%})\n"
                if len(tampered_segs) > 5:
                    findings += f"  ... and {len(tampered_segs) - 5} more\n"
            
            findings += "\n"
        
        findings += "=" * 80 + "\n"
        
        return findings
    
    def compile_ai_explanation(self, analysis_results: Dict[str, Any]) -> str:
        """
        Include AI-generated explanation
        
        Args:
            analysis_results: All analysis results
            
        Returns:
            AI explanation section
        """
        explanation = "\nAI FORENSIC REASONING\n"
        explanation += "=" * 80 + "\n\n"
        
        if "ai_explanation" in analysis_results:
            explanation += analysis_results["ai_explanation"]
        else:
            explanation += "AI explanation not available.\n"
        
        explanation += "\n" + "=" * 80 + "\n"
        
        return explanation
    
    def compile_governance_trail(self, analysis_results: Dict[str, Any]) -> str:
        """
        Include governance audit trail
        
        Args:
            analysis_results: All analysis results
            
        Returns:
            Governance trail section
        """
        trail = "\nGOVERNANCE AUDIT TRAIL\n"
        trail += "=" * 80 + "\n\n"
        
        if "governance_trail" in analysis_results:
            events = analysis_results["governance_trail"]
            trail += f"Total Events: {len(events)}\n\n"
            
            for event in events:
                trail += f"[{event.get('timestamp', 'N/A')}] {event.get('event_type', 'N/A')}\n"
                if event.get('metadata'):
                    for key, value in event['metadata'].items():
                        trail += f"  {key}: {value}\n"
                trail += "\n"
        else:
            trail += "No governance trail available.\n"
        
        trail += "=" * 80 + "\n"
        
        return trail
    
    def generate_json_report(self, analysis_results: Dict[str, Any], 
                            case_id: str) -> str:
        """
        Generate JSON report
        
        Args:
            analysis_results: All analysis results
            case_id: Case identifier
            
        Returns:
            Path to JSON report
        """
        self.logger.info("Generating JSON report")
        
        report_path = REPORTS_DIR / f"{case_id}_report.json"
        
        report_data = {
            "report_metadata": {
                "case_id": case_id,
                "generated_at": datetime.now().isoformat(),
                "system": SYSTEM_METADATA,
            },
            "analysis_results": analysis_results
        }
        import numpy as np
        def make_json_safe(data):
            if isinstance(data, dict):
                return {k: make_json_safe(v) for k, v in data.items()}
            elif isinstance(data, list):
                return [make_json_safe(v) for v in data]
            elif isinstance(data ,np.ndarray):
                return data.tolist()
            elif isinstance(data, (np.bool_, np.bool8)):
                return bool(data)
            elif isinstance(data, (np.integer, np.int32, np.int64)):
                return int(data)
            elif isinstance(data, (np.floating, np.float32, np.float64)):
                return float(data)
            else:
                return data
            
        safe_report_data = make_json_safe(report_data)
        
        with open(report_path, 'w', encoding='utf-8') as f:
            json.dump(safe_report_data, f, indent=2, ensure_ascii=False)
        
        self.logger.info(f"JSON report saved to {report_path}")
        
        return str(report_path)
    
    def generate_text_report(self, analysis_results: Dict[str, Any],
                            case_id: str) -> str:
        """
        Generate human-readable text report
        
        Args:
            analysis_results: All analysis results
            case_id: Case identifier
            
        Returns:
            Path to text report
        """
        self.logger.info("Generating text report")
        
        report_path = REPORTS_DIR / f"{case_id}_report.txt"
        
        # Compile all sections
        report_text = ""
        report_text += "FORENSIC AUDIO ANALYSIS REPORT\n"
        report_text += "=" * 80 + "\n"
        report_text += f"Generated by {SYSTEM_METADATA['name']} v{SYSTEM_METADATA['version']}\n"
        report_text += "=" * 80 + "\n\n"
        
        report_text += self.compile_executive_summary(analysis_results)
        report_text += self.compile_detailed_findings(analysis_results)
        report_text += self.compile_ai_explanation(analysis_results)
        report_text += self.compile_governance_trail(analysis_results)
        
        # Footer
        report_text += "\nREPORT END\n"
        report_text += "=" * 80 + "\n"
        report_text += f"This report was automatically generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        report_text += "For legal proceedings, additional verification by certified forensic experts is recommended.\n"
        
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(report_text)
        
        self.logger.info(f"Text report saved to {report_path}")
        
        return str(report_path)
    
    def generate_pdf_report(self, text_report_path: str, case_id: str) -> Optional[str]:
        """
        Generate PDF report from text report
        
        Args:
            text_report_path: Path to text report
            case_id: Case identifier
            
        Returns:
            Path to PDF report or None if failed
        """
        self.logger.info("Attempting to generate PDF report")
        
        try:
            from reportlab.lib.pagesizes import letter
            from reportlab.lib.styles import getSampleStyleSheet
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
            from reportlab.lib.units import inch
            
            pdf_path = REPORTS_DIR / f"{case_id}_report.pdf"
            
            # Read text report
            with open(text_report_path, 'r', encoding='utf-8') as f:
                text_content = f.read()
            
            # Create PDF
            doc = SimpleDocTemplate(str(pdf_path), pagesize=letter)
            styles = getSampleStyleSheet()
            story = []
            
            # Split into paragraphs
            paragraphs = text_content.split('\n\n')
            
            for para in paragraphs:
                if para.strip():
                    # Use monospace for better formatting
                    p = Paragraph(para.replace('\n', '<br/>'), styles['Normal'])
                    story.append(p)
                    story.append(Spacer(1, 0.2 * inch))
            
            doc.build(story)
            
            self.logger.info(f"PDF report saved to {pdf_path}")
            return str(pdf_path)
            
        except ImportError:
            self.logger.warning("reportlab not installed - PDF generation skipped")
            return None
        except Exception as e:
            self.logger.error(f"PDF generation failed: {e}")
            return None
    
    def generate_report(self, analysis_results: Dict[str, Any],
                       case_id: str, output_format: str = "both") -> Dict[str, Any]:
        """
        Main report generation method
        
        Args:
            analysis_results: All analysis results from R1-R3
            case_id: Case identifier
            output_format: "json", "pdf", or "both"
            
        Returns:
            Report generation results
        """
        self.logger.info(f"Generating forensic report for case {case_id}")
        
        results = {
            "module": "R4_ReportGenerator",
            "timestamp": datetime.now().isoformat(),
            "case_id": case_id
        }
        
        # Generate JSON report
        if output_format in ["json", "both"]:
            json_path = self.generate_json_report(analysis_results, case_id)
            results["json_path"] = json_path
        
        # Generate text report
        text_path = self.generate_text_report(analysis_results, case_id)
        results["text_path"] = text_path
        
        # Generate PDF report
        if output_format in ["pdf", "both"]:
            pdf_path = self.generate_pdf_report(text_path, case_id)
            if pdf_path:
                results["pdf_path"] = pdf_path
        
        self.logger.info("Report generation completed")
        
        return results
    
    def get_output(self) -> Dict[str, Any]:
        """
        Get module output
        
        Returns:
            Module output dictionary
        """
        return {
            "module": "R4_ReportGenerator",
            "status": "ready"
        }

