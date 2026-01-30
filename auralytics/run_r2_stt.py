"""
Independent Runner for R2 - Transcription Module (IBM Speech-to-Text)
Usage: python run_r2_stt.py <audio_file> [--noisy]
"""

import sys
import json
from pathlib import Path
import argparse

# Add parent directory to path
sys.path.append(str(Path(__file__).parent))

from modules.r2_transcription import TranscriptionModule
from utils.audio_utils import AudioProcessor
from utils.logging_utils import AuralyticsLogger


def run_transcription(audio_path: str, noisy: bool = False) -> dict:
    """
    Run transcription independently using IBM Speech-to-Text
    
    Args:
        audio_path: Path to audio file
        noisy: Whether to use noisy environment mode
        
    Returns:
        Transcription results dictionary
    """
    print("=" * 80)
    print("R2 - TRANSCRIPTION MODULE (INDEPENDENT MODE)")
    print("IBM Speech-to-Text Integration")
    print("=" * 80)
    
    # Initialize components
    logger = AuralyticsLogger("R2_Independent")
    audio_processor = AudioProcessor()
    module = TranscriptionModule(logger=logger)
    
    # Check IBM STT availability
    if module.ibm_stt_available:
        print("\n✅ IBM Speech-to-Text: ENABLED")
    else:
        print("\n⚠️  IBM Speech-to-Text: NOT AVAILABLE (using fallback)")
    
    # Load audio
    print(f"\n📁 Loading audio: {audio_path}")
    audio, sr = audio_processor.load_audio(audio_path)
    print(f"   Duration: {len(audio) / sr:.2f}s, Sample Rate: {sr} Hz")
    
    # Run transcription
    print(f"\n🎙️  Transcribing audio (noisy mode: {noisy})...")
    result = module.transcribe(audio, sr, noisy=noisy)
    
    # Display results
    print("\n" + "=" * 80)
    print("TRANSCRIPTION RESULTS")
    print("=" * 80)
    print(f"Method: {result.get('method', 'N/A')}")
    print(f"Confidence: {result.get('confidence', 0):.2%}")
    print(f"Word Count: {result.get('word_count', 0)}")
    print(f"Disfluencies: {result.get('disfluency_count', 0)}")
    
    if 'audio_quality' in result:
        print(f"\nAudio Quality:")
        print(f"   SNR: {result['audio_quality'].get('snr_db', 0):.1f} dB")
        print(f"   Noisy Mode Used: {result['audio_quality'].get('noisy_mode_used', False)}")
    
    print(f"\n📝 Transcript:")
    print("-" * 80)
    print(result.get('text', ''))
    print("-" * 80)
    
    if result.get('disfluencies'):
        print(f"\n🔍 Disfluencies Detected:")
        for disf in result['disfluencies'][:5]:  # Show first 5
            print(f"   - {disf['type']}: '{disf['word']}' at {disf.get('timestamp', 0):.2f}s")
        if len(result['disfluencies']) > 5:
            print(f"   ... and {len(result['disfluencies']) - 5} more")
    
    print("=" * 80)
    
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="R2 - Transcription Module (IBM Speech-to-Text)",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    parser.add_argument(
        "audio_file",
        type=str,
        help="Path to audio file to transcribe"
    )
    
    parser.add_argument(
        "--noisy",
        action="store_true",
        help="Use noisy environment transcription mode"
    )
    
    args = parser.parse_args()
    
    # Validate file exists
    if not Path(args.audio_file).exists():
        print(f"❌ Error: Audio file not found: {args.audio_file}")
        sys.exit(1)
    
    # Run transcription
    try:
        result = run_transcription(args.audio_file, noisy=args.noisy)
        
        # Save to JSON
        output_file = "r2_transcription_result.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2, default=str, ensure_ascii=False)
        print(f"\n💾 Results saved to: {output_file}")
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

