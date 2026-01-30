"""
Independent Runner for R4 - Report Generation Module
Usage: python run_r4_report.py [--case-id CASE_ID]
"""

import sys
import json
from pathlib import Path
import argparse
from datetime import datetime

# Add parent directory to path
sys.path.append(str(Path(__file__).parent))

from modules.r4_report_generator import ReportGeneratorModule
from utils.logging_utils import AuralyticsLogger


def generate_standalone_report(case_id: str = None) -> dict:
    """
    Generate a standalone forensic report with mock data
    
    Args:
        case_id: Optional case identifier
        
    Returns:
        Report generation results dictionary
    """
    print("=" * 80)
    print("R4 - REPORT GENERATION MODULE (INDEPENDENT MODE)")
    print("=" * 80)
    
    # Initialize components
    logger = AuralyticsLogger("R4_Independent")
    module = ReportGeneratorModule(logger=logger)
    
    # Generate case ID if not provided
    if not case_id:
        case_id = f"CASE_STANDALONE_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    
    print(f"\n📋 Case ID: {case_id}")
    
    # Create mock analysis results for demonstration
    print("\n🔧 Creating mock analysis results for demonstration...")
    
    mock_results = {
        "speaker_verification": {
            "module": "R1_SpeakerVerification",
            "verdict": "MATCH",
            "similarity_score": 0.87,
            "confidence": 0.92,
            "mimicry_detected": False,
            "ai_clone_detected": False,
            "feature_comparison": {
                "mfcc_similarity": 0.89,
                "pitch_similarity": 0.85,
                "energy_similarity": 0.88
            }
        },
        "transcription": {
            "module": "R2_Transcription",
            "text": "This is a sample transcription of the audio evidence. "
                   "The speaker discusses the events of the incident in detail. "
                   "Voice activity was detected throughout the recording.",
            "word_count": 23,
            "confidence": 0.85,
            "method": "ibm_speech_to_text",
            "disfluency_count": 2,
            "audio_quality": {
                "snr_db": 18.5,
                "noisy_mode_used": False
            }
        },
        "tampering_detection": {
            "module": "R3_TamperingDetection",
            "verdict": "CLEAN",
            "overall_confidence": 0.91,
            "tampered_percentage": 5.2,
            "detection_method": "ml_model",
            "segments_analyzed": 10,
            "tampered_segments": 0,
            "anomaly_scores": {
                "spectral_continuity": 0.92,
                "noise_consistency": 0.89,
                "temporal_consistency": 0.93
            }
        }
    }
    
    print("   ✅ Mock speaker verification results")
    print("   ✅ Mock transcription results")
    print("   ✅ Mock tampering detection results")
    
    # Generate report
    print("\n📄 Generating forensic report...")
    result = module.generate_report(mock_results, case_id, output_format="both")
    
    # Display results
    print("\n" + "=" * 80)
    print("REPORT GENERATION RESULTS")
    print("=" * 80)
    print(f"Case ID: {case_id}")
    print(f"Report Generated: {result.get('timestamp', 'N/A')}")
    
    if 'json_path' in result:
        print(f"\n📄 JSON Report: {result['json_path']}")
    
    if 'text_path' in result:
        print(f"📄 Text Report: {result['text_path']}")
    
    if 'pdf_path' in result:
        print(f"📄 PDF Report: {result['pdf_path']}")
    
    # Summary
    if 'summary' in result:
        summary = result['summary']
        print(f"\n📊 Report Summary:")
        print(f"   Overall Verdict: {summary.get('overall_verdict', 'N/A')}")
        print(f"   Confidence: {summary.get('overall_confidence', 0):.2%}")
        print(f"   Modules Executed: {len(summary.get('modules_executed', []))}")
    
    print("=" * 80)
    
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="R4 - Report Generation Module (Standalone)",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    parser.add_argument(
        "--case-id",
        type=str,
        default=None,
        help="Case identifier (auto-generated if not provided)"
    )
    
    args = parser.parse_args()
    
    # Generate report
    try:
        result = generate_standalone_report(case_id=args.case_id)
        
        # Save metadata to JSON
        output_file = "r4_report_generation_result.json"
        with open(output_file, 'w') as f:
            json.dump(result, f, indent=2, default=str)
        print(f"\n💾 Metadata saved to: {output_file}")
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

