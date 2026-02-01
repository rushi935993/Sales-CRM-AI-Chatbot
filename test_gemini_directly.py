import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

def test_gemini():
    try:
        api_key = os.getenv("GEMINI_API_KEY")
        print(f"API Key length: {len(api_key)}")
        print(f"API Key starts with: {api_key[:10]}...")
        
        genai.configure(api_key=api_key)
        
        
        print("Available models:")
        for model in genai.list_models():
            if 'generateContent' in model.supported_generation_methods:
                print(f" - {model.name}")
        
        
        model = genai.GenerativeModel('gemini-1.5-flash')
        
        test_prompt = "Hello, please respond with a short greeting."
        print(f"\nTesting with prompt: {test_prompt}")
        
        response = model.generate_content(test_prompt)
        
        print(f"✅ Success! Response: {response.text}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        print(f"Full traceback: {traceback.format_exc()}")

if __name__ == "__main__":
    test_gemini()