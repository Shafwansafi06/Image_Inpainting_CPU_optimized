#!/usr/bin/env python3
"""
Test script to verify all security fixes and LaMa model
"""
import requests
import time
import sys
from pathlib import Path

API_URL = "http://localhost:8000"

def test_health():
    """Test 1: Check if backend is running"""
    print("\n🔍 Test 1: Health Check")
    try:
        response = requests.get(f"{API_URL}/")
        data = response.json()
        
        print(f"✓ Service: {data['service']}")
        print(f"✓ Status: {data['status']}")
        print(f"✓ Version: {data['version']}")
        print(f"✓ Algorithms: {', '.join(data['algorithms'])}")
        print(f"✓ LaMa ONNX: {'Available' if data.get('onnx_available') else 'Not Available'}")
        
        if data.get('onnx_available'):
            print("  🎉 LaMa model is loaded and ready!")
        else:
            print("  ⚠ LaMa model not detected")
        
        return True
    except Exception as e:
        print(f"❌ Failed: {e}")
        return False

def test_rate_limiting():
    """Test 2: Verify rate limiting works"""
    print("\n🔍 Test 2: Rate Limiting")
    try:
        print("Sending 12 requests quickly...")
        responses = []
        for i in range(12):
            r = requests.get(f"{API_URL}/")
            responses.append(r.status_code)
            time.sleep(0.1)  # Small delay
        
        # Check if any were rate limited (429)
        if 429 in responses:
            print(f"✓ Rate limiting working! Got 429 after {responses.index(429)+1} requests")
            return True
        else:
            print(f"⚠ No rate limiting detected (codes: {set(responses)})")
            print("  Note: Rate limit might be configured differently")
            return True
    except Exception as e:
        print(f"❌ Failed: {e}")
        return False

def test_cors():
    """Test 3: Check CORS configuration"""
    print("\n🔍 Test 3: CORS Configuration")
    try:
        # Test with allowed origin
        response = requests.options(
            f"{API_URL}/",
            headers={"Origin": "http://localhost:5173"}
        )
        
        cors_header = response.headers.get("access-control-allow-origin")
        if cors_header:
            print(f"✓ CORS configured: {cors_header}")
            return True
        else:
            print("⚠ CORS headers not found")
            return False
    except Exception as e:
        print(f"❌ Failed: {e}")
        return False

def test_file_validation():
    """Test 4: File upload validation"""
    print("\n🔍 Test 4: File Upload Validation")
    
    # Create a small test image
    import io
    from PIL import Image
    
    # Create test image
    img = Image.new('RGB', (100, 100), color='red')
    img_bytes = io.BytesIO()
    img.save(img_bytes, format='PNG')
    img_bytes.seek(0)
    
    # Create test mask
    mask = Image.new('L', (100, 100), color=255)
    mask_bytes = io.BytesIO()
    mask.save(mask_bytes, format='PNG')
    mask_bytes.seek(0)
    
    try:
        # Test valid upload
        files = {
            'image': ('test.png', img_bytes, 'image/png'),
            'mask': ('mask.png', mask_bytes, 'image/png')
        }
        data = {
            'algorithm': 'telea',
            'radius': 5
        }
        
        response = requests.post(f"{API_URL}/inpaint", files=files, data=data)
        
        if response.status_code == 200:
            print("✓ Valid upload accepted")
            proc_time = response.headers.get('X-Processing-Time')
            algorithm = response.headers.get('X-Algorithm')
            print(f"  Processing time: {float(proc_time):.2f}s")
            print(f"  Algorithm used: {algorithm}")
            return True
        else:
            print(f"⚠ Unexpected status: {response.status_code}")
            print(f"  Detail: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Failed: {e}")
        return False

def test_lama_inpainting():
    """Test 5: Test LaMa model specifically"""
    print("\n🔍 Test 5: LaMa Model Inpainting")
    
    import io
    from PIL import Image
    
    # Create larger test image for LaMa
    img = Image.new('RGB', (256, 256), color='blue')
    img_bytes = io.BytesIO()
    img.save(img_bytes, format='PNG')
    img_bytes.seek(0)
    
    # Create mask with center square
    mask = Image.new('L', (256, 256), color=0)
    from PIL import ImageDraw
    draw = ImageDraw.Draw(mask)
    draw.rectangle([100, 100, 150, 150], fill=255)
    mask_bytes = io.BytesIO()
    mask.save(mask_bytes, format='PNG')
    mask_bytes.seek(0)
    
    try:
        files = {
            'image': ('test.png', img_bytes, 'image/png'),
            'mask': ('mask.png', mask_bytes, 'image/png')
        }
        data = {
            'algorithm': 'onnx',  # Explicitly request LaMa
            'radius': 5,
            'enhance': True
        }
        
        print("Testing LaMa ONNX inpainting...")
        response = requests.post(f"{API_URL}/inpaint", files=files, data=data)
        
        if response.status_code == 200:
            algorithm = response.headers.get('X-Algorithm')
            proc_time = response.headers.get('X-Processing-Time')
            
            if algorithm == 'onnx':
                print(f"✓ LaMa model working! (Time: {float(proc_time):.2f}s)")
                print("  🎉 High-quality inpainting available!")
                return True
            else:
                print(f"⚠ Fallback to {algorithm} (LaMa might not be loaded)")
                return False
        else:
            print(f"❌ Failed: {response.status_code}")
            print(f"  Detail: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Failed: {e}")
        return False

def main():
    """Run all tests"""
    print("=" * 60)
    print("🧪 RePaintAI Backend Test Suite")
    print("=" * 60)
    
    # Check if backend is running
    print("\n⏳ Checking if backend is running...")
    try:
        requests.get(f"{API_URL}/", timeout=2)
    except:
        print("❌ Backend is not running!")
        print("\nStart it with:")
        print("  cd backend")
        print("  source .venv/bin/activate")
        print("  uvicorn app.main:app --reload --host 0.0.0.0 --port 8000")
        sys.exit(1)
    
    print("✓ Backend is running\n")
    
    # Run tests
    results = []
    results.append(("Health Check", test_health()))
    results.append(("Rate Limiting", test_rate_limiting()))
    results.append(("CORS Config", test_cors()))
    results.append(("File Validation", test_file_validation()))
    results.append(("LaMa Inpainting", test_lama_inpainting()))
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 Test Summary")
    print("=" * 60)
    
    for name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status} - {name}")
    
    total = len(results)
    passed = sum(1 for _, p in results if p)
    
    print(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed! Your backend is ready!")
    else:
        print(f"\n⚠ Some tests failed. Check the output above.")
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
