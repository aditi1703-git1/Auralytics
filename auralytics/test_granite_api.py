"""
Test IBM Granite API Integration
Quick test to verify Granite AI can generate explanations
"""

import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add parent directory to path
sys.path.append(os.path.dirname(__file__))

from core.ai_integrations import GraniteAI

def test_granite():
    """Test Granite AI explanation generation"""
    print("=" * 80)
    print("TESTING IBM GRANITE (WATSONX.AI) INTEGRATION")
    print("=" * 80)
    print()
    
    # Initialize Granite AI
    granite = GraniteAI()
    
    if not granite.enabled:
        print("❌ Granite AI is not enabled. Check your .env file.")
        return
    
    print(f"✅ Granite AI initialized")
    print(f"   Endpoint: {granite.api_endpoint}")
    print(f"   Model: {granite.model}")
    print()
    
    # Test with simple analysis results
    test_results = {
        "verdict": "MATCH",
        "similarity_score": 0.87,
        "confidence": 0.92,
        "analysis_type": "speaker_verification"
    }
    
    print("📝 Generating explanation for test results...")
    print(f"   Input: {test_results}")
    print()
    
    try:
        explanation = granite.generate_explanation(
            test_results,
            context="Testing IBM Granite API integration",
            language="en"
        )
        
        print("✅ Explanation generated successfully!")
        print()
        print("=" * 80)
        print("GENERATED EXPLANATION:")
        print("=" * 80)
        print(explanation)
        print("=" * 80)
        
    except Exception as e:
        print(f"❌ Error generating explanation: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_granite()

