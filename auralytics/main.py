"""
Auralytics Main Pipeline
Entry point for forensic audio analysis

Usage:
    python main.py --audio <path_to_audio> [--reference <path_to_reference>] [--case-id <id>]
"""

import argparse
import sys
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent))

from core.auralytics_core import AuralyticsCore
from utils.logging_utils import setup_logger
from config import SYSTEM_METADATA, GRANITE_CONFIG, WATSONX_GOVERNANCE_CONFIG
import os


def print_banner():
    """Print Auralytics banner"""
    banner = f"""
    {'=' * 80}

      █████╗ ██╗   ██╗██████╗  █████╗ ██╗  ██╗   ██╗████████╗██╗ ██████╗███╗   ██╗
     ██╔══██╗██║   ██║██╔══██╗██╔══██╗██║  ╚██╗ ██╔╝╚══██╔══╝██║██╔════╝████╗  ██║
     ███████║██║   ██║██████╔╝███████║██║   ╚████╔╝    ██║   ██║██║     ██╔██╗ ██║
     ██╔══██║██║   ██║██╔══██╗██╔══██║██║    ╚██╔╝     ██║   ██║██║     ██║╚██╗██║
     ██║  ██║╚██████╔╝██║  ██║██║  ██║███████╗██║      ██║   ██║╚██████╗██║ ╚████║
     ╚═╝  ╚═╝ ╚═════╝ ╚═╝  ╚═╝╚═╝  ╚═╝╚══════╝╚═╝      ╚═╝   ╚═╝ ╚═════╝╚═╝  ╚═══╝

    {SYSTEM_METADATA['description']}
    Version: {SYSTEM_METADATA['version']}

    {'=' * 80}
    """
    print(banner)

    # Show IBM service status
    print("\n🔌 IBM Service Status:")

    # Check IBM Speech-to-Text
    stt_enabled = bool(os.getenv("IBM_STT_API_KEY") and os.getenv("IBM_STT_URL"))
    print(f"   {'✅' if stt_enabled else '⚠️ '} IBM Speech-to-Text: {'ENABLED' if stt_enabled else 'NOT CONFIGURED'}")

    # Check IBM Granite
    granite_enabled = bool(GRANITE_CONFIG["api_endpoint"] and GRANITE_CONFIG["api_key"])
    print(f"   {'✅' if granite_enabled else '⚠️ '} IBM Granite (Watsonx.ai): {'ENABLED' if granite_enabled else 'NOT CONFIGURED'}")

    # Check IBM Watsonx.governance
    gov_enabled = bool(WATSONX_GOVERNANCE_CONFIG["api_endpoint"] and WATSONX_GOVERNANCE_CONFIG["api_key"])
    print(f"   {'✅' if gov_enabled else '⚠️ '} IBM Watsonx.governance: {'ENABLED' if gov_enabled else 'NOT CONFIGURED'}")

    if not (stt_enabled or granite_enabled or gov_enabled):
        print("\n   💡 Tip: Run 'python verify_ibm_integrations.py' to test IBM service connectivity")

    print()


def parse_arguments():
    """Parse command line arguments"""
    parser = argparse.ArgumentParser(
        description="Auralytics - Modular AI Forensic Audio Analyst",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    parser.add_argument(
        "--audio",
        type=str,
        required=True,
        help="Path to audio evidence file"
    )
    
    parser.add_argument(
        "--reference",
        type=str,
        default=None,
        help="Path to reference audio for speaker verification (optional)"
    )
    
    parser.add_argument(
        "--case-id",
        type=str,
        default=None,
        help="Case identifier (auto-generated if not provided)"
    )
    
    parser.add_argument(
        "--output-format",
        type=str,
        choices=["json", "pdf", "both"],
        default="both",
        help="Report output format (default: both)"
    )
    
    parser.add_argument(
        "--noisy",
        action="store_true",
        help="Use noisy environment transcription mode"
    )
    
    parser.add_argument(
        "--skip-speaker-verification",
        action="store_true",
        help="Skip speaker verification module"
    )
    
    parser.add_argument(
        "--skip-transcription",
        action="store_true",
        help="Skip transcription module"
    )
    
    parser.add_argument(
        "--skip-tampering",
        action="store_true",
        help="Skip tampering detection module"
    )
    
    return parser.parse_args()


def run_full_pipeline(args):
    """
    Run complete forensic analysis pipeline
    
    Args:
        args: Command line arguments
    """
    print_banner()
    
    # Validate audio file
    audio_path = Path(args.audio)
    if not audio_path.exists():
        print(f"❌ Error: Audio file not found: {args.audio}")
        sys.exit(1)
    
    # Validate reference audio if provided
    if args.reference:
        reference_path = Path(args.reference)
        if not reference_path.exists():
            print(f"❌ Error: Reference audio file not found: {args.reference}")
            sys.exit(1)
    
    print(f"\n📁 Evidence Audio: {audio_path.name}")
    if args.reference:
        print(f"📁 Reference Audio: {Path(args.reference).name}")
    print()
    
    # Initialize Auralytics Core
    print("🚀 Initializing Auralytics Core...")
    core = AuralyticsCore(case_id=args.case_id)
    print(f"✅ Case ID: {core.case_id}\n")
    
    # Step 1: Ingest Audio
    print("=" * 80)
    print("STEP 1: AUDIO INGESTION")
    print("=" * 80)
    core.ingest_audio(str(audio_path), preprocess=True)
    print("✅ Audio ingested and preprocessed\n")
    
    # Step 2: Speaker Verification
    if not args.skip_speaker_verification:
        print("=" * 80)
        print("STEP 2: SPEAKER IDENTITY VERIFICATION (R1)")
        print("=" * 80)
        r1_result = core.run_speaker_verification(args.reference)
        print(f"✅ Verdict: {r1_result.get('verdict', 'N/A')}")
        if 'similarity_score' in r1_result:
            print(f"   Similarity: {r1_result['similarity_score']:.1%}")
        print()
    
    # Step 3: Transcription
    if not args.skip_transcription:
        print("=" * 80)
        print("STEP 3: TRANSCRIPTION (R2)")
        print("=" * 80)
        r2_result = core.run_transcription(noisy=args.noisy)
        print(f"✅ Transcribed {r2_result.get('word_count', 0)} words")
        print(f"   Confidence: {r2_result.get('confidence', 0):.1%}")
        print(f"   Preview: {r2_result.get('text', '')[:100]}...")
        print()
    
    # Step 4: Tampering Detection
    if not args.skip_tampering:
        print("=" * 80)
        print("STEP 4: TAMPERING DETECTION (R3)")
        print("=" * 80)
        r3_result = core.run_tampering_detection()
        print(f"✅ Verdict: {r3_result.get('verdict', 'N/A')}")
        print(f"   Overall Confidence: {r3_result.get('overall_confidence', 0):.1%}")
        print(f"   Tampered: {r3_result.get('tampered_percentage', 0):.1f}%")
        print()
    
    # Step 5: Generate Report
    print("=" * 80)
    print("STEP 5: FORENSIC REPORT GENERATION (R4)")
    print("=" * 80)
    r4_result = core.generate_report(output_format=args.output_format)
    print("✅ Report generated successfully")
    
    if "json_path" in r4_result:
        print(f"   📄 JSON Report: {r4_result['json_path']}")
    if "text_path" in r4_result:
        print(f"   📄 Text Report: {r4_result['text_path']}")
    if "pdf_path" in r4_result:
        print(f"   📄 PDF Report: {r4_result['pdf_path']}")
    print()
    
    # Summary
    print("=" * 80)
    print("ANALYSIS COMPLETE")
    print("=" * 80)
    summary = core.get_case_summary()
    print(f"Case ID: {summary['case_id']}")
    print(f"Modules Executed: {', '.join(summary['modules_executed'])}")
    print(f"Governance Events: {summary['governance_events']}")
    print()
    print("✅ Forensic analysis completed successfully!")
    print("=" * 80)


def run_interactive_mode():
    """Run in interactive mode"""
    print_banner()
    print("\n🎯 INTERACTIVE MODE\n")
    
    # Get audio file
    audio_path = input("Enter path to audio evidence file: ").strip()
    if not Path(audio_path).exists():
        print(f"❌ Error: File not found: {audio_path}")
        return
    
    # Get reference audio (optional)
    reference_path = input("Enter path to reference audio (press Enter to skip): ").strip()
    if reference_path and not Path(reference_path).exists():
        print(f"❌ Error: File not found: {reference_path}")
        return
    
    # Get case ID (optional)
    case_id = input("Enter case ID (press Enter for auto-generated): ").strip()
    
    # Create args object
    class Args:
        pass
    
    args = Args()
    args.audio = audio_path
    args.reference = reference_path if reference_path else None
    args.case_id = case_id if case_id else None
    args.output_format = "both"
    args.noisy = False
    args.skip_speaker_verification = False
    args.skip_transcription = False
    args.skip_tampering = False
    
    # Run pipeline
    run_full_pipeline(args)


def main():
    """Main entry point"""
    try:
        # Check if running with arguments
        if len(sys.argv) > 1:
            args = parse_arguments()
            run_full_pipeline(args)
        else:
            # Run in interactive mode
            run_interactive_mode()
    
    except KeyboardInterrupt:
        print("\n\n⚠️  Analysis interrupted by user")
        sys.exit(0)
    
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()

