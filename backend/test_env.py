#!/usr/bin/env python3
"""
Test script to verify environment variables are loaded correctly
"""
import os
from dotenv import load_dotenv

# Load .env file
load_dotenv('../.env')

print("🔍 Environment Variable Test")
print("=" * 50)

# Check Gemini API key
gemini_key = os.getenv('GEMINI_API_KEY')
if gemini_key:
    # Show only first and last 4 characters for security
    masked_key = f"{gemini_key[:4]}...{gemini_key[-4:]}" if len(gemini_key) > 8 else "***"
    print(f"✓ GEMINI_API_KEY: {masked_key}")
    print(f"  Length: {len(gemini_key)} characters")
else:
    print("✗ GEMINI_API_KEY: Not found")
    print("  Please add to .env file:")
    print("  GEMINI_API_KEY=your_key_here")

print("=" * 50)

# Test Gemini import
try:
    import google.generativeai as genai
    print("✓ google-generativeai package: Installed")

    if gemini_key:
        try:
            genai.configure(api_key=gemini_key)  # type: ignore
            model = genai.GenerativeModel('gemini-1.5-flash')  # type: ignore
            print("✓ Gemini API: Successfully configured")
            print("✓ Model: gemini-1.5-flash ready")
        except Exception as e:
            print(f"✗ Gemini API configuration failed: {e}")

except ImportError:
    print("✗ google-generativeai package: Not installed")
    print("  Install with: pip install google-generativeai")

print("=" * 50)
print("\nIf all checks pass, your Gemini integration is ready! 🎉")
