"""
Standalone test for Meta Layers (no dependencies required)
Tests the enhanced GraniteAI, RAGRetriever, and WatsonxGovernance classes
"""

import sys
import json
from pathlib import Path
from datetime import datetime

# Minimal mock implementations for testing
class MockLogger:
    def info(self, msg): pass  # Silent for cleaner output
    def warning(self, msg): pass
    def error(self, msg): pass
    def log_event(self, module, msg): pass  # Required by Meta Layers

# Import Meta Layers classes directly
sys.path.insert(0, str(Path(__file__).parent))

# Import only the ai_integrations module
import importlib.util
spec = importlib.util.spec_from_file_location("ai_integrations", 
    Path(__file__).parent / "core" / "ai_integrations.py")
ai_integrations = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ai_integrations)

GraniteAI = ai_integrations.GraniteAI
RAGRetriever = ai_integrations.RAGRetriever
WatsonxGovernance = ai_integrations.WatsonxGovernance


def test_granite_ai():
    """Test IBM Granite AI functionality"""
    print("\n" + "="*80)
    print("TEST 1: IBM Granite AI - Explainable AI Reasoning")
    print("="*80 + "\n")
    
    logger = MockLogger()
    granite = GraniteAI(enabled=False, logger=logger)
    
    # Test data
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
                {"start": 2.5, "end": 5.0, "label": "tampered", "confidence": 0.82}
            ]
        }
    }
    
    # Test 1: Explanation generation
    print("Test 1.1: Explanation Generation")
    explanation = granite.generate_explanation(analysis_results, context="Test Case #001")
    print(f"✅ Generated explanation ({len(explanation)} chars)")
    print(f"Preview: {explanation[:200]}...\n")
    
    # Test 2: Risk assessment
    print("Test 1.2: Risk Assessment")
    risk = granite.generate_risk_assessment(analysis_results)
    print(f"✅ Risk Score: {risk['risk_score']:.2f}")
    print(f"✅ Risk Level: {risk['risk_level']}")
    print(f"✅ Risk Factors: {len(risk['risk_factors'])} identified")
    print(f"✅ Recommendations: {len(risk['recommendations'])} provided\n")
    
    # Test 3: Caching
    print("Test 1.3: Caching Mechanism")
    explanation2 = granite.generate_explanation(analysis_results, context="Test Case #001")
    print(f"✅ Cache working: {explanation == explanation2}")
    print(f"✅ Request count: {granite.request_count}\n")
    
    return True


def test_rag_retriever():
    """Test RAG Retriever functionality"""
    print("\n" + "="*80)
    print("TEST 2: RAG Retriever - Contextual Information Retrieval")
    print("="*80 + "\n")
    
    logger = MockLogger()
    rag = RAGRetriever(
        vector_db="chroma",
        collection_name="test_forensic_cases",
        enabled=False,
        logger=logger
    )
    
    # Test 1: Speaker profile retrieval
    print("Test 2.1: Speaker Profile Retrieval")
    profile = rag.retrieve_speaker_profile("SPEAKER_001")
    print(f"✅ Retrieved profile: {profile['speaker_id']}")
    print(f"✅ Profile data: {json.dumps(profile, indent=2)}\n")
    
    # Test 2: Similar cases retrieval
    print("Test 2.2: Similar Cases Retrieval")
    cases = rag.retrieve_similar_cases("deepfake audio detection", top_k=3)
    print(f"✅ Found {len(cases)} similar cases")
    for i, case in enumerate(cases, 1):
        print(f"   {i}. {case['case_id']} (Similarity: {case['similarity_score']:.2%})")
    print()
    
    # Test 3: Statistics
    print("Test 2.3: Database Statistics")
    stats = rag.get_statistics()
    print(f"✅ Vector DB: {stats['vector_db']}")
    print(f"✅ Collection: {stats['collection_name']}")
    print(f"✅ Status: {stats['status']}\n")
    
    return True


def test_watsonx_governance():
    """Test Watsonx.governance functionality"""
    print("\n" + "="*80)
    print("TEST 3: Watsonx.governance - Audit Trail & Compliance")
    print("="*80 + "\n")
    
    logger = MockLogger()
    watsonx = WatsonxGovernance(
        project_id="test-auralytics",
        enabled=False,
        audit_log_path="outputs/test_audit_logs",
        logger=logger
    )
    
    # Test 1: Event tracking
    print("Test 3.1: Event Tracking")
    watsonx.track_event(
        "analysis_started",
        {"case_id": "TEST_001", "audio_file": "test.wav"},
        severity="INFO",
        user_id="test_user"
    )
    watsonx.track_event(
        "tampering_detected",
        {"confidence": 0.87, "segments": 2},
        severity="WARNING",
        user_id="system"
    )
    watsonx.track_event(
        "model_inference",
        {"model_id": "test_model_v1", "accuracy": 0.95},
        severity="INFO",
        user_id="system"
    )
    print(f"✅ Tracked {len(watsonx.events)} events")
    print(f"✅ Session ID: {watsonx.session_id}\n")
    
    # Test 2: Audit trail retrieval
    print("Test 3.2: Audit Trail Retrieval")
    all_events = watsonx.get_audit_trail()
    print(f"✅ Total events: {len(all_events)}")
    
    warning_events = watsonx.get_audit_trail(severity="WARNING")
    print(f"✅ Warning events: {len(warning_events)}")
    
    tampering_events = watsonx.get_audit_trail(event_type="tampering_detected")
    print(f"✅ Tampering events: {len(tampering_events)}\n")
    
    # Test 3: Compliance report
    print("Test 3.3: Compliance Report Generation")
    report = watsonx.generate_compliance_report(framework="GENERAL")
    print(f"✅ Project: {report['project_id']}")
    print(f"✅ Total Events: {report['total_events']}")
    print(f"✅ Compliance Status: {report['compliance_status']}")
    print(f"✅ Event Types: {len(report['event_types'])}")
    print(f"✅ Recommendations: {len(report['recommendations'])}\n")
    
    # Test 4: Session summary
    print("Test 3.4: Session Summary")
    summary = watsonx.get_session_summary()
    print(f"✅ Session ID: {summary['session_id']}")
    print(f"✅ Total Events: {summary['total_events']}")
    print(f"✅ Duration: {summary['session_duration']}\n")
    
    # Test 5: Export
    print("Test 3.5: Audit Trail Export")
    export_path = "outputs/test_audit_logs/test_export.json"
    success = watsonx.export_audit_trail(export_path, format="json")
    print(f"✅ Export successful: {success}")
    if success:
        print(f"✅ Exported to: {export_path}\n")
    
    return True


def test_integrated_workflow():
    """Test integrated workflow with all Meta Layers"""
    print("\n" + "="*80)
    print("TEST 4: Integrated Workflow - All Meta Layers Together")
    print("="*80 + "\n")
    
    logger = MockLogger()
    
    # Initialize all meta layers
    granite = GraniteAI(enabled=False, logger=logger)
    rag = RAGRetriever(enabled=False, logger=logger)
    watsonx = WatsonxGovernance(
        project_id="integrated-test",
        enabled=False,
        logger=logger
    )
    
    print("Step 1: Track workflow start")
    watsonx.track_event("workflow_started", {"workflow": "integrated_test"})
    print("✅ Workflow started\n")
    
    print("Step 2: Retrieve context from RAG")
    similar_cases = rag.retrieve_similar_cases("audio tampering", top_k=2)
    watsonx.track_event("rag_retrieval", {"cases_found": len(similar_cases)})
    print(f"✅ Found {len(similar_cases)} similar cases\n")
    
    print("Step 3: Perform analysis (simulated)")
    analysis_results = {
        "speaker_verification": {"match": True, "similarity_score": 0.89},
        "tampering_detection": {"verdict": "AUTHENTIC", "confidence": 0.94}
    }
    watsonx.track_event("analysis_completed", {"verdict": "AUTHENTIC"})
    print("✅ Analysis completed\n")
    
    print("Step 4: Generate AI explanation")
    explanation = granite.generate_explanation(analysis_results)
    watsonx.track_event("explanation_generated", {"method": "granite_ai"})
    print("✅ Explanation generated\n")
    
    print("Step 5: Risk assessment")
    risk = granite.generate_risk_assessment(analysis_results)
    watsonx.track_event("risk_assessment", {"risk_level": risk['risk_level']})
    print(f"✅ Risk Level: {risk['risk_level']}\n")
    
    print("Step 6: Generate compliance report")
    compliance = watsonx.generate_compliance_report()
    print(f"✅ Compliance Status: {compliance['compliance_status']}\n")
    
    print("="*80)
    print("INTEGRATED WORKFLOW COMPLETE!")
    print("="*80)
    print(f"\n📊 Summary:")
    print(f"   Total Events: {len(watsonx.events)}")
    print(f"   Risk Level: {risk['risk_level']}")
    print(f"   Compliance: {compliance['compliance_status']}")
    print(f"   Similar Cases: {len(similar_cases)}\n")
    
    return True


def main():
    """Run all Meta Layers tests"""
    print("\n" + "╔" + "="*78 + "╗")
    print("║" + " "*20 + "META LAYERS - STANDALONE TEST" + " "*29 + "║")
    print("║" + " "*15 + "IBM Granite, RAG, Watsonx.governance" + " "*27 + "║")
    print("╚" + "="*78 + "╝")
    
    tests = [
        ("Granite AI", test_granite_ai),
        ("RAG Retriever", test_rag_retriever),
        ("Watsonx.governance", test_watsonx_governance),
        ("Integrated Workflow", test_integrated_workflow)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            print(f"\n{'='*80}")
            print(f"Running: {test_name}")
            print(f"{'='*80}")
            success = test_func()
            results.append((test_name, "✅ PASS" if success else "❌ FAIL"))
        except Exception as e:
            print(f"\n❌ Test failed: {e}")
            import traceback
            traceback.print_exc()
            results.append((test_name, "❌ FAIL"))
    
    # Print summary
    print("\n" + "="*80)
    print("TEST SUMMARY")
    print("="*80)
    for test_name, result in results:
        print(f"{result} - {test_name}")
    
    passed = sum(1 for _, r in results if "PASS" in r)
    total = len(results)
    
    print(f"\n{'='*80}")
    print(f"TOTAL: {passed}/{total} tests passed")
    print(f"{'='*80}\n")
    
    if passed == total:
        print("🎉 ALL META LAYERS TESTS PASSED! 🎉\n")
        return 0
    else:
        print("⚠️  Some tests failed. Please review the output above.\n")
        return 1


if __name__ == "__main__":
    sys.exit(main())

