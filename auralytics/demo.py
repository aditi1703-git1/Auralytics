"""
Auralytics Demo Script
Demonstrates system capabilities with synthetic audio
"""

import numpy as np
import soundfile as sf
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).parent))

from core.auralytics_core import AuralyticsCore


def generate_demo_audio(duration=5.0, sample_rate=16000, frequency=440):
    """
    Generate a simple demo audio file (sine wave with some variation)
    
    Args:
        duration: Duration in seconds
        sample_rate: Sample rate
        frequency: Base frequency in Hz
        
    Returns:
        Audio waveform
    """
    t = np.linspace(0, duration, int(sample_rate * duration))
    
    # Create a more complex waveform (speech-like)
    audio = np.sin(2 * np.pi * frequency * t)  # Base tone
    audio += 0.3 * np.sin(2 * np.pi * (frequency * 2) * t)  # Harmonic
    audio += 0.1 * np.random.randn(len(t))  # Noise
    
    # Add amplitude modulation (speech-like envelope)
    envelope = 0.5 + 0.5 * np.sin(2 * np.pi * 3 * t)
    audio = audio * envelope
    
    # Normalize
    audio = audio / np.max(np.abs(audio)) * 0.8
    
    return audio


def create_demo_files():
    """Create demo audio files for testing"""
    print("🎵 Creating demo audio files...")
    
    data_dir = Path("auralytics/data")
    data_dir.mkdir(parents=True, exist_ok=True)
    
    # Create evidence audio (5 seconds)
    evidence_audio = generate_demo_audio(duration=5.0, frequency=440)
    evidence_path = data_dir / "demo_evidence.wav"
    sf.write(evidence_path, evidence_audio, 16000)
    print(f"✅ Created: {evidence_path}")
    
    # Create reference audio (3 seconds, similar frequency)
    reference_audio = generate_demo_audio(duration=3.0, frequency=445)
    reference_path = data_dir / "demo_reference.wav"
    sf.write(reference_path, reference_audio, 16000)
    print(f"✅ Created: {reference_path}")
    
    # Create tampered audio (with a splice)
    tampered_audio = generate_demo_audio(duration=3.0, frequency=440)
    splice = generate_demo_audio(duration=2.0, frequency=880)  # Different frequency
    tampered_audio = np.concatenate([tampered_audio, splice])
    tampered_path = data_dir / "demo_tampered.wav"
    sf.write(tampered_path, tampered_audio, 16000)
    print(f"✅ Created: {tampered_path}")
    
    return evidence_path, reference_path, tampered_path


def run_demo():
    """Run complete demo analysis"""
    print("\n" + "=" * 80)
    print("AURALYTICS DEMO - Forensic Audio Analysis System")
    print("=" * 80 + "\n")
    
    # Create demo files
    evidence_path, reference_path, tampered_path = create_demo_files()
    
    print("\n" + "=" * 80)
    print("DEMO 1: Full Analysis with Reference Audio")
    print("=" * 80 + "\n")
    
    # Initialize Auralytics
    core = AuralyticsCore(case_id="DEMO_001")
    
    # Run full analysis
    print("🔍 Running full forensic analysis...\n")
    
    try:
        results = core.run_full_analysis(
            audio_path=str(evidence_path),
            reference_audio_path=str(reference_path),
            output_format="both"
        )
        
        print("\n✅ Analysis completed successfully!")
        print("\n📊 Results Summary:")
        print(f"   Case ID: {results['case_id']}")
        
        if 'speaker_verification' in results:
            sv = results['speaker_verification']
            print(f"   Speaker Verification: {sv.get('verdict', 'N/A')}")
            print(f"   Similarity: {sv.get('similarity_score', 0):.1%}")
        
        if 'transcription' in results:
            trans = results['transcription']
            print(f"   Transcription: {trans.get('word_count', 0)} words")
        
        if 'tampering_detection' in results:
            td = results['tampering_detection']
            print(f"   Tampering: {td.get('verdict', 'N/A')}")
            print(f"   Tampered: {td.get('tampered_percentage', 0):.1f}%")
        
        if 'report' in results:
            report = results['report']
            print(f"\n📄 Reports generated:")
            if 'json_path' in report:
                print(f"   - {report['json_path']}")
            if 'text_path' in report:
                print(f"   - {report['text_path']}")
            if 'pdf_path' in report:
                print(f"   - {report['pdf_path']}")
        
    except Exception as e:
        print(f"\n❌ Error during analysis: {e}")
        import traceback
        traceback.print_exc()
    
    # Demo 2: Tampering detection on tampered audio
    print("\n" + "=" * 80)
    print("DEMO 2: Tampering Detection on Spliced Audio")
    print("=" * 80 + "\n")
    
    core2 = AuralyticsCore(case_id="DEMO_002")
    
    try:
        print("🔍 Analyzing tampered audio...\n")
        
        core2.ingest_audio(str(tampered_path), preprocess=True)
        td_result = core2.run_tampering_detection()
        
        print(f"✅ Tampering Detection Results:")
        print(f"   Verdict: {td_result.get('verdict', 'N/A')}")
        print(f"   Overall Confidence: {td_result.get('overall_confidence', 0):.1%}")
        print(f"   Tampered Percentage: {td_result.get('tampered_percentage', 0):.1f}%")
        print(f"   Tampered Segments: {td_result.get('tampered_segment_count', 0)}/{td_result.get('segment_count', 0)}")
        
        if 'visualization_path' in td_result:
            print(f"\n📊 Visualization saved: {td_result['visualization_path']}")
        
    except Exception as e:
        print(f"\n❌ Error during tampering detection: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n" + "=" * 80)
    print("DEMO COMPLETE")
    print("=" * 80)
    print("\n✅ Check the 'outputs' directory for generated reports and visualizations!")
    print("   - outputs/reports/     (JSON, text, PDF reports)")
    print("   - outputs/graphs/      (Timeline visualizations)")
    print("   - outputs/transcripts/ (Transcription files)")
    print("\n💡 To run with your own audio:")
    print("   python main.py --audio your_audio.wav --reference reference.wav")
    print()


if __name__ == "__main__":
    try:
        run_demo()
    except KeyboardInterrupt:
        print("\n\n⚠️  Demo interrupted by user")
    except Exception as e:
        print(f"\n❌ Demo failed: {e}")
        import traceback
        traceback.print_exc()

