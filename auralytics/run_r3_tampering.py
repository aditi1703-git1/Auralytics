"""
Independent Runner for R3 - Tampering Detection Module
Usage: python run_r3_tampering.py <audio_file>
"""

import sys
import json
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent))

from modules.r3_tampering_detection import TamperingDetectionModule
from utils.audio_utils import AudioProcessor
from utils.logging_utils import AuralyticsLogger


def detect_tampering(audio_path: str) -> dict:
    """
    Run tampering detection independently
    
    Args:
        audio_path: Path to audio file
        
    Returns:
        Tampering detection results dictionary
    """
    print("=" * 80)
    print("R3 - TAMPERING DETECTION MODULE (INDEPENDENT MODE)")
    print("=" * 80)
    
    # Initialize components
    logger = AuralyticsLogger("R3_Independent")
    audio_processor = AudioProcessor()
    module = TamperingDetectionModule(logger=logger, use_ml_model=True)
    
    # Check ML model availability
    if module.use_ml_model:
        print("\n✅ ML Model: ENABLED")
        if module.model_metadata:
            print(f"   Model ID: {module.model_metadata.get('model_id', 'N/A')}")
            print(f"   Accuracy: {module.model_metadata.get('metrics', {}).get('val_accuracy', 0):.2%}")
    else:
        print("\n⚠️  ML Model: NOT AVAILABLE (using rule-based detection)")
    
    # Load audio
    print(f"\n📁 Loading audio: {audio_path}")
    audio, sr = audio_processor.load_audio(audio_path)
    print(f"   Duration: {len(audio) / sr:.2f}s, Sample Rate: {sr} Hz")
    
    # Run tampering detection
    print("\n🔍 Analyzing audio for tampering...")
    result = module.detect_tampering(audio, sr)
    
    # Display results
    print("\n" + "=" * 80)
    print("TAMPERING DETECTION RESULTS")
    print("=" * 80)
    print(f"Verdict: {result.get('verdict', 'N/A')}")
    print(f"Overall Confidence: {result.get('overall_confidence', 0):.2%}")
    print(f"Tampered Percentage: {result.get('tampered_percentage', 0):.1f}%")
    
    if 'detection_method' in result:
        print(f"Detection Method: {result['detection_method']}")
    
    # Segment analysis
    if 'segments' in result and result['segments']:
        print(f"\n📊 Segment Analysis ({len(result['segments'])} segments):")
        
        tampered_segments = [s for s in result['segments'] if s.get('label') == 'tampered']
        clean_segments = [s for s in result['segments'] if s.get('label') == 'clean']
        
        print(f"   Tampered: {len(tampered_segments)}")
        print(f"   Clean: {len(clean_segments)}")
        
        if tampered_segments:
            print(f"\n⚠️  Tampered Segments:")
            for seg in tampered_segments[:5]:  # Show first 5
                print(f"   - {seg.get('start_time', 0):.2f}s - {seg.get('end_time', 0):.2f}s "
                      f"(confidence: {seg.get('confidence', 0):.2%})")
            if len(tampered_segments) > 5:
                print(f"   ... and {len(tampered_segments) - 5} more")
    
    # Anomaly scores
    if 'anomaly_scores' in result:
        scores = result['anomaly_scores']
        print(f"\n🔬 Anomaly Analysis:")
        print(f"   Spectral Continuity: {scores.get('spectral_continuity', 0):.2%}")
        print(f"   Noise Consistency: {scores.get('noise_consistency', 0):.2%}")
        print(f"   Temporal Consistency: {scores.get('temporal_consistency', 0):.2%}")
    
    # Visualization
    if 'timeline_graph' in result:
        print(f"\n📈 Timeline visualization saved to: {result['timeline_graph']}")
    
    print("=" * 80)
    
    return result


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python run_r3_tampering.py <audio_file>")
        print("\nExample:")
        print("  python run_r3_tampering.py data/suspicious_audio.wav")
        sys.exit(1)
    
    audio_file = sys.argv[1]
    
    # Validate file exists
    if not Path(audio_file).exists():
        print(f"❌ Error: Audio file not found: {audio_file}")
        sys.exit(1)
    
    # Run tampering detection
    try:
        result = detect_tampering(audio_file)
        
        # Save to JSON
        output_file = "r3_tampering_detection_result.json"
        with open(output_file, 'w') as f:
            json.dump(result, f, indent=2, default=str)
        print(f"\n💾 Results saved to: {output_file}")
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

