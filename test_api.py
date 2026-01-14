"""
Test Flask API endpoints
Run this after starting the server with: python app.py
"""
import requests
import sys

API_URL = "http://localhost:5000"

print("=" * 50)
print("TESTING FLASK API")
print("=" * 50)

# Test 1: Health check
print("\n[1] Testing /health endpoint...")
try:
    response = requests.get(f"{API_URL}/health", timeout=5)
    if response.status_code == 200:
        print("✓ Health check passed")
        print(f"   Response: {response.json()}")
    else:
        print(f"✗ Health check failed: {response.status_code}")
except Exception as e:
    print(f"✗ Cannot connect to server: {e}")
    print("\nMake sure the server is running:")
    print("  python app.py")
    sys.exit(1)

# Test 2: /detect endpoint (without image)
print("\n[2] Testing /detect endpoint (error case)...")
try:
    response = requests.post(f"{API_URL}/detect", timeout=5)
    if response.status_code == 400:
        print("✓ Correctly returns error for missing image")
        print(f"   Response: {response.json()}")
    else:
        print(f"✗ Unexpected status: {response.status_code}")
except Exception as e:
    print(f"✗ Request failed: {e}")

print("\n" + "=" * 50)
print("API TESTS COMPLETE")
print("=" * 50)
print("\nTo test with real image:")
print("  curl -X POST -F \"image=@your_car_image.jpg\" http://localhost:5000/detect")
print("\nOr use Python:")
print("  files = {'image': open('car.jpg', 'rb')}")
print("  response = requests.post('http://localhost:5000/detect', files=files)")
print("  print(response.json())")
