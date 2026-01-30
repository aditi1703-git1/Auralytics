"""
Test if IBM API keys are actually working and calling the services
This script will make REAL API calls to verify the keys are valid
"""

import os
import requests
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Get API keys from .env
IBM_STT_API_KEY = os.getenv("IBM_STT_API_KEY", "")
IBM_STT_URL = os.getenv("IBM_STT_URL", "")
IBM_GRANITE_API_KEY = os.getenv("IBM_GRANITE_API_KEY", "")
IBM_GRANITE_URL = os.getenv("IBM_GRANITE_URL", "")
IBM_GRANITE_PROJECT_ID = os.getenv("IBM_GRANITE_PROJECT_ID", "")
IBM_GRANITE_SPACE_ID = os.getenv("IBM_GRANITE_SPACE_ID", "")
IBM_GOV_API_KEY = os.getenv("IBM_GOV_API_KEY", "")
IBM_GOV_URL = os.getenv("IBM_GOV_URL", "")

print("=" * 80)
print("TESTING IBM API KEYS - REAL API CALLS")
print("=" * 80)
print()

# ============================================================================
# TEST 1: IBM Cloud IAM Token Generation
# ============================================================================
print("TEST 1: IBM Cloud IAM Token Generation")
print("-" * 80)

def get_iam_token(api_key, service_name):
    """Get IBM Cloud IAM access token from API key"""
    if not api_key:
        print(f"❌ {service_name}: No API key found in .env file")
        return None
    
    try:
        print(f"🔄 {service_name}: Requesting IAM token from IBM Cloud...")
        url = "https://iam.cloud.ibm.com/identity/token"
        headers = {"Content-Type": "application/x-www-form-urlencoded"}
        data = {
            "grant_type": "urn:ibm:params:oauth:grant-type:apikey",
            "apikey": api_key
        }
        
        response = requests.post(url, headers=headers, data=data, timeout=15)
        
        if response.status_code == 200:
            token = response.json().get("access_token")
            print(f"✅ {service_name}: IAM token obtained successfully!")
            print(f"   Token (first 20 chars): {token[:20]}...")
            return token
        else:
            print(f"❌ {service_name}: Failed to get IAM token")
            print(f"   Status: {response.status_code}")
            print(f"   Response: {response.text[:200]}")
            return None
            
    except Exception as e:
        print(f"❌ {service_name}: Error getting IAM token: {e}")
        return None

# Test Granite API key
granite_token = get_iam_token(IBM_GRANITE_API_KEY, "Granite AI")
print()

# Test Governance API key
gov_token = get_iam_token(IBM_GOV_API_KEY, "Watsonx.governance")
print()

# ============================================================================
# TEST 2: IBM Speech-to-Text API
# ============================================================================
print("TEST 2: IBM Speech-to-Text API")
print("-" * 80)

if not IBM_STT_API_KEY or not IBM_STT_URL:
    print("❌ Speech-to-Text: Credentials not configured")
else:
    try:
        print("🔄 Testing Speech-to-Text API with sample audio...")
        
        # Create a minimal WAV file (1 second of silence)
        import wave
        import struct
        
        temp_wav = "temp_test_audio.wav"
        with wave.open(temp_wav, 'w') as wav_file:
            wav_file.setnchannels(1)  # Mono
            wav_file.setsampwidth(2)  # 16-bit
            wav_file.setframerate(16000)  # 16kHz
            # Write 1 second of silence
            for _ in range(16000):
                wav_file.writeframes(struct.pack('h', 0))
        
        # Call IBM STT API
        with open(temp_wav, 'rb') as audio_file:
            response = requests.post(
                f"{IBM_STT_URL}/v1/recognize",
                headers={"Content-Type": "audio/wav"},
                auth=("apikey", IBM_STT_API_KEY),
                data=audio_file,
                timeout=30
            )
        
        # Clean up temp file
        os.remove(temp_wav)
        
        if response.status_code == 200:
            print("✅ Speech-to-Text: API call successful!")
            print(f"   Response: {response.json()}")
        else:
            print(f"❌ Speech-to-Text: API call failed")
            print(f"   Status: {response.status_code}")
            print(f"   Response: {response.text[:200]}")
            
    except Exception as e:
        print(f"❌ Speech-to-Text: Error: {e}")

print()

# ============================================================================
# TEST 3: IBM Watsonx.ai (Granite) API
# ============================================================================
print("TEST 3: IBM Watsonx.ai (Granite) API")
print("-" * 80)

if not granite_token:
    print("❌ Granite AI: Cannot test - no valid IAM token")
elif not IBM_GRANITE_URL:
    print("❌ Granite AI: URL not configured")
elif not IBM_GRANITE_SPACE_ID and not IBM_GRANITE_PROJECT_ID:
    print("❌ Granite AI: Neither Space ID nor Project ID configured")
    print("   Please set IBM_GRANITE_SPACE_ID in .env")
else:
    try:
        print("🔄 Testing Granite AI with simple prompt...")

        if IBM_GRANITE_SPACE_ID:
            print(f"   Using Space ID: {IBM_GRANITE_SPACE_ID}")
        else:
            print(f"   Using Project ID: {IBM_GRANITE_PROJECT_ID}")

        # Build payload (prefer space_id over project_id)
        payload = {
            "model_id": "ibm/granite-3-8b-instruct",
            "input": "Say 'Hello, IBM Watsonx.ai is working!' and nothing else.",
            "parameters": {
                "decoding_method": "greedy",
                "max_new_tokens": 20,
                "min_new_tokens": 1,
                "temperature": 0.1
            }
        }

        # Add space_id or project_id (space_id takes precedence)
        if IBM_GRANITE_SPACE_ID:
            payload["space_id"] = IBM_GRANITE_SPACE_ID
        else:
            payload["project_id"] = IBM_GRANITE_PROJECT_ID

        response = requests.post(
            f"{IBM_GRANITE_URL}/ml/v1/text/generation?version=2023-05-29",
            headers={
                "Authorization": f"Bearer {granite_token}",
                "Content-Type": "application/json"
            },
            json=payload,
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            generated_text = result.get("results", [{}])[0].get("generated_text", "")
            print("✅ Granite AI: API call successful!")
            print(f"   Generated text: {generated_text}")
            print(f"   Full response: {result}")
        else:
            print(f"❌ Granite AI: API call failed")
            print(f"   Status: {response.status_code}")
            print(f"   Response: {response.text[:500]}")
            
    except Exception as e:
        print(f"❌ Granite AI: Error: {e}")

print()

# ============================================================================
# SUMMARY
# ============================================================================
print("=" * 80)
print("SUMMARY")
print("=" * 80)

print("\n📋 API Key Status:")
print(f"   IBM Speech-to-Text API Key: {'✅ Present' if IBM_STT_API_KEY else '❌ Missing'}")
print(f"   IBM Granite API Key:        {'✅ Present' if IBM_GRANITE_API_KEY else '❌ Missing'}")
print(f"   IBM Governance API Key:     {'✅ Present' if IBM_GOV_API_KEY else '❌ Missing'}")

print("\n🔑 IAM Token Generation:")
print(f"   Granite AI:          {'✅ Success' if granite_token else '❌ Failed'}")
print(f"   Watsonx.governance:  {'✅ Success' if gov_token else '❌ Failed'}")

print("\n💡 Recommendation:")
if granite_token and gov_token:
    print("   ✅ All API keys are valid and working!")
    print("   ✅ The system is using REAL IBM services, not mock data")
else:
    print("   ⚠️  Some API keys may be invalid or expired")
    print("   ⚠️  The system may be running in MOCK mode")
    print("   ⚠️  Check your .env file and verify the API keys")

print()
print("=" * 80)

