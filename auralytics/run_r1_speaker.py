"""
Independent Runner for R1 - Speaker Verification Module
Usage: python run_r1_speaker.py <evidence_audio> <reference_audio>
"""

import sys
import json
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent))

from modules.r1_speaker_verification import SpeakerVerificationModule
from utils.audio_utils import AudioProcessor
from utils.logging_utils import AuralyticsLogger


def run_speaker_verification(evidence_path: str, reference_path: str) -> dict:
    """
    Run speaker verification independently
    
    Args:
        evidence_path: Path to evidence audio file
        reference_path: Path to reference audio file
        
    Returns:
        Verification results dictionary
    """
    print("=" * 80)
    print("R1 - SPEAKER VERIFICATION MODULE (INDEPENDENT MODE)")
    print("=" * 80)
    
    # Initialize components
    logger = AuralyticsLogger("R1_Independent")
    audio_processor = AudioProcessor()
    module = SpeakerVerificationModule(logger=logger)
    
    # Load evidence audio
    print(f"\n📁 Loading evidence audio: {evidence_path}")
    evidence_audio, evidence_sr = audio_processor.load_audio(evidence_path)
    print(f"   Duration: {len(evidence_audio) / evidence_sr:.2f}s, Sample Rate: {evidence_sr} Hz")

    # Load reference audio (just for display info)
    print(f"\n📁 Loading reference audio: {reference_path}")
    reference_audio, reference_sr = audio_processor.load_audio(reference_path)
    print(f"   Duration: {len(reference_audio) / reference_sr:.2f}s, Sample Rate: {reference_sr} Hz")

    # Run verification (verify_speaker expects: reference_path, evidence_audio, sample_rate)
    print("\n🔍 Running speaker verification...")
    result = module.verify_speaker(reference_path, evidence_audio, evidence_sr)
    
    # Display results
    print("\n" + "=" * 80)
    print("VERIFICATION RESULTS")
    print("=" * 80)
    print(f"Verdict: {result.get('verdict', 'N/A')}")
    print(f"Similarity Score: {result.get('similarity_score', 0):.2%}")
    print(f"Confidence: {result.get('confidence', 0):.2%}")
    
    if 'mimicry_detected' in result:
        print(f"Mimicry Detected: {result['mimicry_detected']}")
    
    if 'ai_clone_detected' in result:
        print(f"AI Clone Detected: {result['ai_clone_detected']}")
    
    print("\n📊 Feature Comparison:")
    if 'feature_comparison' in result:
        for feature, score in result['feature_comparison'].items():
            print(f"   {feature}: {score:.2%}")
    
    print("=" * 80)
    
    return result


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python run_r1_speaker.py <evidence_audio> <reference_audio>")
        print("\nExample:")
        print("  python run_r1_speaker.py data/fake_audio.wav data/real_audio.wav")
        sys.exit(1)
    
    evidence_file = sys.argv[1]
    reference_file = sys.argv[2]
    
    # Validate files exist
    if not Path(evidence_file).exists():
        print(f"❌ Error: Evidence file not found: {evidence_file}")
        sys.exit(1)
    
    if not Path(reference_file).exists():
        print(f"❌ Error: Reference file not found: {reference_file}")
        sys.exit(1)
    
    # Run verification
    try:
        result = run_speaker_verification(evidence_file, reference_file)
        
        # Optionally save to JSON
        output_file = "r1_speaker_verification_result.json"
        with open(output_file, 'w') as f:
            json.dump(result, f, indent=2, default=str)
        print(f"\n💾 Results saved to: {output_file}")
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

