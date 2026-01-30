"""
Meta Layers Demo - IBM Granite, RAG, and Watsonx.governance
Demonstrates the enhanced AI integration capabilities
"""

import sys
from pathlib import Path
import json

# Add parent directory to path
sys.path.append(str(Path(__file__).parent))

from core.ai_integrations import GraniteAI, RAGRetriever, WatsonxGovernance
from utils.logging_utils import AuralyticsLogger


def demo_granite_ai():
    """Demonstrate IBM Granite AI integration"""
    print("=" * 80)
    print("GRANITE AI - Explainable AI Reasoning")
    print("=" * 80)
    print()
    
    # Initialize Granite AI (mock mode)
    granite = GraniteAI(enabled=False)
    
    # Sample analysis results
    analysis_results = {
        "speaker_verification": {
            "match": True,
            "similarity_score": 0.87,
            "confidence": 0.92
        },
        "tampering_detection": {
            "verdict": "TAMPERED",
            "confidence": 0.78,
            "segments": [
                {"start": 0.0, "end": 2.5, "label": "authentic", "confidence": 0.95},
                {"start": 2.5, "end": 5.0, "label": "tampered", "confidence": 0.82},
                {"start": 5.0, "end": 7.5, "label": "authentic", "confidence": 0.91}
            ]
        },
        "transcription": {
            "text": "This is a test audio recording for forensic analysis.",
            "word_count": 9
        }
    }
    
    print("📊 Generating explanation from analysis results...")
    print()
    
    # Generate explanation
    explanation = granite.generate_explanation(
        analysis_results,
        context="Evidence from Case #2025-001"
    )
    
    print("✅ EXPLANATION:")
    print("-" * 80)
    print(explanation)
    print("-" * 80)
    print()
    
    # Generate risk assessment
    print("🎯 Generating risk assessment...")
    print()
    
    risk_assessment = granite.generate_risk_assessment(analysis_results)
    
    print("✅ RISK ASSESSMENT:")
    print(f"   Risk Score: {risk_assessment['risk_score']:.2f}")
    print(f"   Risk Level: {risk_assessment['risk_level']}")
    print(f"   Risk Factors:")
    for factor in risk_assessment['risk_factors']:
        print(f"      - {factor}")
    print(f"   Recommendations:")
    for rec in risk_assessment['recommendations']:
        print(f"      - {rec}")
    print()


def demo_rag_retriever():
    """Demonstrate RAG retriever integration"""
    print("=" * 80)
    print("RAG RETRIEVER - Contextual Information Retrieval")
    print("=" * 80)
    print()
    
    # Initialize RAG (mock mode)
    rag = RAGRetriever(
        vector_db="chroma",
        collection_name="forensic_cases",
        enabled=False
    )
    
    print("📚 Retrieving speaker profile...")
    print()
    
    # Retrieve speaker profile
    profile = rag.retrieve_speaker_profile("SPEAKER_001")
    
    print("✅ SPEAKER PROFILE:")
    print(json.dumps(profile, indent=2))
    print()
    
    print("🔍 Retrieving similar cases...")
    print()
    
    # Retrieve similar cases
    similar_cases = rag.retrieve_similar_cases(
        query="audio tampering with voice synthesis",
        top_k=3
    )
    
    print("✅ SIMILAR CASES:")
    for i, case in enumerate(similar_cases, 1):
        print(f"   {i}. {case['case_id']} (Similarity: {case['similarity_score']:.2%})")
        print(f"      Description: {case['description']}")
        print(f"      Date: {case['date']}")
        print()
    
    # Get statistics
    stats = rag.get_statistics()
    print("📊 RAG STATISTICS:")
    print(json.dumps(stats, indent=2))
    print()


def demo_watsonx_governance():
    """Demonstrate Watsonx.governance integration"""
    print("=" * 80)
    print("WATSONX.GOVERNANCE - Audit Trail & Compliance")
    print("=" * 80)
    print()
    
    # Initialize Watsonx.governance (mock mode)
    logger = AuralyticsLogger(case_id="DEMO_META_LAYERS")
    watsonx = WatsonxGovernance(
        project_id="auralytics-demo",
        enabled=False,
        audit_log_path="outputs/audit_logs",
        logger=logger
    )
    
    print(f"📝 Session ID: {watsonx.session_id}")
    print()
    
    # Track various events
    print("🔄 Tracking governance events...")
    print()
    
    watsonx.track_event(
        event_type="analysis_started",
        metadata={"case_id": "CASE_2025_001", "audio_file": "evidence.wav"},
        severity="INFO",
        user_id="analyst_001"
    )
    
    watsonx.track_event(
        event_type="model_inference",
        metadata={"model_id": "auralytics_detector_v1", "confidence": 0.87},
        severity="INFO",
        user_id="system"
    )
    
    watsonx.track_event(
        event_type="tampering_detected",
        metadata={"segments": 1, "confidence": 0.82},
        severity="WARNING",
        user_id="system"
    )
    
    watsonx.track_event(
        event_type="data_access",
        metadata={"resource": "speaker_database", "action": "read"},
        severity="INFO",
        user_id="analyst_001"
    )
    
    watsonx.track_event(
        event_type="report_generated",
        metadata={"format": "pdf", "pages": 5},
        severity="INFO",
        user_id="analyst_001"
    )
    
    print(f"✅ Tracked {len(watsonx.events)} events")
    print()
    
    # Get audit trail
    print("📋 AUDIT TRAIL:")
    print("-" * 80)
    for event in watsonx.get_audit_trail():
        print(f"[{event['timestamp']}] {event['event_type']} ({event['severity']})")
        print(f"   User: {event['user_id']}")
        print(f"   Metadata: {event['metadata']}")
        print()
    
    # Generate compliance report
    print("📊 Generating compliance report...")
    print()
    
    compliance_report = watsonx.generate_compliance_report(framework="GENERAL")
    
    print("✅ COMPLIANCE REPORT:")
    print(f"   Project: {compliance_report['project_id']}")
    print(f"   Session: {compliance_report['session_id']}")
    print(f"   Total Events: {compliance_report['total_events']}")
    print(f"   Compliance Status: {compliance_report['compliance_status']}")
    print()
    print("   Event Types:")
    for event_type, count in compliance_report['event_types'].items():
        print(f"      - {event_type}: {count}")
    print()
    print("   Severity Counts:")
    for severity, count in compliance_report['severity_counts'].items():
        print(f"      - {severity}: {count}")
    print()
    print("   Recommendations:")
    for rec in compliance_report['recommendations']:
        print(f"      - {rec}")
    print()
    
    # Export audit trail
    print("💾 Exporting audit trail...")
    output_path = "outputs/audit_logs/demo_audit_trail.json"
    success = watsonx.export_audit_trail(output_path, format="json")
    
    if success:
        print(f"✅ Audit trail exported to: {output_path}")
    else:
        print("❌ Failed to export audit trail")
    print()
    
    # Get session summary
    summary = watsonx.get_session_summary()
    print("📈 SESSION SUMMARY:")
    print(json.dumps(summary, indent=2))
    print()


def demo_integrated_workflow():
    """Demonstrate integrated workflow with all meta layers"""
    print("=" * 80)
    print("INTEGRATED WORKFLOW - All Meta Layers Together")
    print("=" * 80)
    print()
    
    # Initialize all meta layers
    logger = AuralyticsLogger(case_id="INTEGRATED_DEMO")
    
    granite = GraniteAI(enabled=False, logger=logger)
    rag = RAGRetriever(enabled=False, logger=logger)
    watsonx = WatsonxGovernance(
        project_id="auralytics-integrated",
        enabled=False,
        logger=logger
    )
    
    print("🚀 Starting integrated forensic analysis workflow...")
    print()
    
    # Step 1: Track analysis start
    watsonx.track_event(
        "workflow_started",
        {"workflow": "integrated_demo"},
        severity="INFO"
    )
    
    # Step 2: Retrieve context from RAG
    print("📚 Step 1: Retrieving contextual information...")
    similar_cases = rag.retrieve_similar_cases("deepfake audio detection", top_k=2)
    print(f"   Found {len(similar_cases)} similar cases")
    print()
    
    watsonx.track_event(
        "rag_retrieval",
        {"cases_found": len(similar_cases)},
        severity="INFO"
    )
    
    # Step 3: Perform analysis (simulated)
    print("🔬 Step 2: Performing forensic analysis...")
    analysis_results = {
        "speaker_verification": {"match": True, "similarity_score": 0.89},
        "tampering_detection": {"verdict": "AUTHENTIC", "confidence": 0.94},
        "transcription": {"text": "Sample audio for testing", "word_count": 4}
    }
    print("   Analysis complete")
    print()
    
    watsonx.track_event(
        "analysis_completed",
        {"verdict": "AUTHENTIC", "confidence": 0.94},
        severity="INFO"
    )
    
    # Step 4: Generate explanation with Granite
    print("🧠 Step 3: Generating AI explanation...")
    explanation = granite.generate_explanation(analysis_results)
    print("   Explanation generated")
    print()
    
    watsonx.track_event(
        "explanation_generated",
        {"method": "granite_ai"},
        severity="INFO"
    )
    
    # Step 5: Risk assessment
    print("🎯 Step 4: Performing risk assessment...")
    risk = granite.generate_risk_assessment(analysis_results)
    print(f"   Risk Level: {risk['risk_level']}")
    print()
    
    watsonx.track_event(
        "risk_assessment",
        {"risk_level": risk['risk_level'], "risk_score": risk['risk_score']},
        severity="INFO" if risk['risk_level'] == "LOW" else "WARNING"
    )
    
    # Step 6: Generate compliance report
    print("📊 Step 5: Generating compliance report...")
    compliance = watsonx.generate_compliance_report()
    print(f"   Compliance Status: {compliance['compliance_status']}")
    print()
    
    # Final summary
    print("=" * 80)
    print("✅ INTEGRATED WORKFLOW COMPLETE!")
    print("=" * 80)
    print()
    print("📊 Summary:")
    print(f"   Total Events Tracked: {len(watsonx.events)}")
    print(f"   Risk Level: {risk['risk_level']}")
    print(f"   Compliance Status: {compliance['compliance_status']}")
    print(f"   Similar Cases Found: {len(similar_cases)}")
    print()


def main():
    """Run all meta layer demos"""
    print()
    print("╔" + "=" * 78 + "╗")
    print("║" + " " * 20 + "AURALYTICS - META LAYERS DEMO" + " " * 29 + "║")
    print("║" + " " * 15 + "IBM Granite, RAG, Watsonx.governance" + " " * 27 + "║")
    print("╚" + "=" * 78 + "╝")
    print()
    
    try:
        # Demo 1: Granite AI
        demo_granite_ai()
        input("Press Enter to continue to RAG demo...")
        print("\n")
        
        # Demo 2: RAG Retriever
        demo_rag_retriever()
        input("Press Enter to continue to Watsonx.governance demo...")
        print("\n")
        
        # Demo 3: Watsonx.governance
        demo_watsonx_governance()
        input("Press Enter to continue to integrated workflow demo...")
        print("\n")
        
        # Demo 4: Integrated workflow
        demo_integrated_workflow()
        
        print("=" * 80)
        print("🎉 ALL META LAYER DEMOS COMPLETE!")
        print("=" * 80)
        print()
        print("💡 Next Steps:")
        print("   1. Enable meta layers by setting enabled=True")
        print("   2. Configure API endpoints and keys in config.py")
        print("   3. Install optional dependencies (chromadb, requests)")
        print("   4. Integrate with Layer 2 forensic workflow")
        print()
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Demo interrupted by user")
    except Exception as e:
        print(f"\n❌ Demo failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()

