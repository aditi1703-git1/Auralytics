"""
List available IBM Watsonx.ai models
"""

import os
import requests
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def get_iam_token(api_key):
    """Get IBM Cloud IAM access token from API key"""
    try:
        url = "https://iam.cloud.ibm.com/identity/token"
        headers = {"Content-Type": "application/x-www-form-urlencoded"}
        data = {
            "grant_type": "urn:ibm:params:oauth:grant-type:apikey",
            "apikey": api_key
        }
        res = requests.post(url, headers=headers, data=data, timeout=15)
        if res.status_code == 200:
            return res.json().get("access_token")
        return None
    except Exception as e:
        print(f"Error getting IAM token: {e}")
        return None

def list_models():
    """List available foundation models"""
    api_key = os.getenv("IBM_GRANITE_API_KEY")
    api_url = os.getenv("IBM_GRANITE_URL")
    
    if not api_key or not api_url:
        print("❌ Missing IBM_GRANITE_API_KEY or IBM_GRANITE_URL in .env")
        return
    
    print("Getting IAM token...")
    token = get_iam_token(api_key)
    
    if not token:
        print("❌ Failed to get IAM token")
        return
    
    print("✅ IAM token obtained")
    print()
    print("Fetching available models...")
    print("=" * 80)
    
    try:
        # List foundation models
        response = requests.get(
            f"{api_url}/ml/v1/foundation_model_specs?version=2023-05-29",
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json"
            },
            timeout=30
        )
        
        if response.status_code == 200:
            data = response.json()
            models = data.get("resources", [])
            
            print(f"Found {len(models)} available models:")
            print("=" * 80)

            # Show all models
            granite_models = []
            for model in models:
                model_id = model.get("model_id", "")
                tasks = model.get("tasks", [])
                label = model.get("label", "N/A")

                print(f"\n📝 Model ID: {model_id}")
                print(f"   Tasks: {tasks}")
                print(f"   Label: {label}")

                # Collect Granite models
                if "granite" in model_id.lower():
                    granite_models.append(model_id)

            print()
            print("=" * 80)

            if granite_models:
                print(f"\n🎯 Found {len(granite_models)} Granite models:")
                for model_id in granite_models:
                    print(f"   • {model_id}")
            else:
                print("\n⚠️ No Granite models found. Showing all models above.")
        else:
            print(f"❌ API Error {response.status_code}: {response.text}")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    list_models()

