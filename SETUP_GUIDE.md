# 🚀 Quick Setup Guide - RePaintAI with Security Fixes

This guide will help you set up the backend with **all security fixes applied** and the **LaMa model** for high-quality inpainting.

## ⚡ Quick Start (5 minutes)

### Option 1: Automated Setup (Recommended)

```bash
# Run the setup script
./setup_backend.sh
```

This will:
- ✅ Create virtual environment
- ✅ Install all dependencies (including slowapi, huggingface-hub)
- ✅ Download LaMa model (~200MB)
- ✅ Create necessary directories
- ✅ Set up .env configuration

### Option 2: Manual Setup

```bash
# 1. Go to backend directory
cd backend

# 2. Create virtual environment
python3 -m venv .venv
source .venv/bin/activate

# 3. Install dependencies
pip install -r app/requirements.txt

# 4. Create directories
mkdir -p app/models logs

# 5. Download LaMa model
python3 download_lama_alternative.py
# Or if that fails:
# python3 download_lama_model.py

# 6. Copy environment file
cp ../.env.example ../.env
# Edit .env and add your GEMINI_API_KEY (optional)
```

---

## 🔑 Configuration

### 1. Edit `.env` file

```bash
nano .env  # or use your favorite editor
```

Add your Gemini API key (optional, for AI-powered masking):
```bash
GEMINI_API_KEY=your_actual_key_here
```

Get your key at: https://makersuite.google.com/app/apikey

### 2. Configure CORS for your frontend

In `.env`, update allowed origins:
```bash
ALLOWED_ORIGINS=http://localhost:5173,http://yourdomain.com
```

---

## 🎨 LaMa Model Setup

### What is LaMa?

LaMa (Large Mask Inpainting) is a state-of-the-art deep learning model that provides **photorealistic inpainting results**, especially for:
- ✅ Large areas
- ✅ Complex textures
- ✅ Face inpainting
- ✅ High-quality restoration

### Download Methods

#### Method 1: Using Hugging Face Hub (Recommended)

```bash
cd backend
python3 download_lama_alternative.py
```

This uses Hugging Face's reliable download system with resume support.

#### Method 2: Direct Download

```bash
cd backend
python3 download_lama_model.py
```

Uses requests library with progress bar.

#### Method 3: Manual Download

If automated methods fail:

1. Visit: https://huggingface.co/smartywu/big-lama
2. Download `lama_fp32.onnx` (~200MB)
3. Save to: `backend/app/models/lama_fp32.onnx`

### Verify Installation

```bash
# Check if model exists
ls -lh backend/app/models/lama_fp32.onnx

# Should show ~200MB file
```

---

## 🚀 Starting the Backend

### Basic API (OpenCV + Optional LaMa)

```bash
cd backend
source .venv/bin/activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Features:
- ✅ Telea algorithm (fast)
- ✅ Navier-Stokes algorithm (balanced)
- ✅ LaMa ONNX (high quality, if model downloaded)
- ✅ **Security fixes applied**
- ✅ **Rate limiting (10 req/min)**
- ✅ **File size validation (50MB max)**
- ✅ **Memory management**

### Advanced API (SAM + Gemini + LaMa)

```bash
cd backend
source .venv/bin/activate
uvicorn app.main_advanced:app --reload --host 0.0.0.0 --port 8000
```

Additional features:
- ✅ SAM segmentation (click-to-mask)
- ✅ Gemini AI (text-to-mask)
- ✅ All basic features

---

## ✅ Security Fixes Applied

### What Was Fixed:

1. **File Upload Validation** ✅
   - Maximum file size: 50MB
   - Allowed types: PNG, JPG, WEBP
   - Dimension limits: 8192x8192px

2. **CORS Configuration** ✅
   - Restricted to specific origins
   - Limited HTTP methods (GET, POST, OPTIONS)
   - Specific headers only

3. **Rate Limiting** ✅
   - Basic inpaint: 10 requests/minute
   - Advanced inpaint: 5 requests/minute
   - Preview/analysis: 20 requests/minute

4. **Memory Management** ✅
   - Automatic cleanup of large arrays
   - Context managers for processing
   - Explicit garbage collection

5. **API Key Security** ✅
   - Loaded from environment only
   - Validated format
   - Masked in logs

6. **Proper Logging** ✅
   - Structured logging with levels
   - Log rotation support
   - No sensitive data in logs

7. **Input Validation** ✅
   - Image dimension checks
   - Parameter validation
   - Safe error messages

8. **Error Handling** ✅
   - Doesn't expose internals
   - Proper HTTP status codes
   - User-friendly messages

---

## 🧪 Testing Your Setup

### 1. Check Backend Health

```bash
curl http://localhost:8000/
```

Expected response:
```json
{
  "service": "RePaintAI",
  "status": "running",
  "version": "1.0.0",
  "algorithms": ["telea", "navier-stokes"],
  "onnx_available": true
}
```

### 2. Test LaMa Model

```bash
# Check if ONNX is available in response
curl http://localhost:8000/ | grep onnx_available

# Should show: "onnx_available": true
```

### 3. Test Rate Limiting

```bash
# Run 11 requests quickly
for i in {1..11}; do
  curl -s -o /dev/null -w "%{http_code}\n" http://localhost:8000/ &
done
wait

# 11th request should return 429 (Too Many Requests)
```

### 4. Test File Size Limit

```bash
# Create a large test file
dd if=/dev/zero of=large.jpg bs=1M count=60

# Try to upload (should fail with 413)
curl -X POST http://localhost:8000/inpaint \
  -F "image=@large.jpg" \
  -F "mask=@large.jpg"

# Clean up
rm large.jpg
```

### 5. View API Documentation

Open in browser: http://localhost:8000/docs

---

## 📊 Performance Comparison

### Algorithm Speed & Quality

```
Algorithm         Speed    Quality   Best For
─────────────────────────────────────────────────
Telea            ⚡⚡⚡⚡    ⭐⭐⭐      Small regions, watermarks
Navier-Stokes    ⚡⚡⚡      ⭐⭐⭐⭐    Medium regions, textures
LaMa ONNX        ⚡⚡        ⭐⭐⭐⭐⭐  Large regions, faces, complex
```

### When to Use Each:

- **Telea**: Quick edits, small objects, watermark removal
- **Navier-Stokes**: Textured backgrounds, medium-sized regions
- **LaMa**: Best quality needed, large areas, photorealistic results

---

## 🔧 Troubleshooting

### LaMa Model Not Loading

**Symptom**: `onnx_available: false` in API response

**Solutions**:
```bash
# Check if file exists
ls -lh backend/app/models/lama_fp32.onnx

# Re-download
cd backend
python3 download_lama_alternative.py

# Check ONNX runtime
pip install --upgrade onnxruntime
```

### Rate Limiting Too Strict

Edit `.env`:
```bash
RATE_LIMIT_INPAINT=20  # Increase from 10
```

Restart backend.

### Memory Issues

Reduce max image dimension in `.env`:
```bash
DEFAULT_MAX_DIMENSION=512  # Lower from 1024
```

### Import Errors

```bash
# Reinstall dependencies
cd backend
source .venv/bin/activate
pip install -r app/requirements.txt --upgrade
```

### CORS Errors from Frontend

1. Check `.env` has correct origins:
```bash
ALLOWED_ORIGINS=http://localhost:5173
```

2. Restart backend
3. Clear browser cache

---

## 📚 API Usage Examples

### Basic Inpainting with LaMa

```python
import requests

# Prepare files
files = {
    'image': open('photo.jpg', 'rb'),
    'mask': open('mask.png', 'rb')
}

# Settings for LaMa
data = {
    'algorithm': 'onnx',  # Use LaMa
    'radius': 5,
    'enhance': True,
    'resize': True
}

# Send request
response = requests.post(
    'http://localhost:8000/inpaint',
    files=files,
    data=data
)

# Save result
with open('result.png', 'wb') as f:
    f.write(response.content)

# Check processing time
print(f"Processed in: {response.headers.get('X-Processing-Time')}s")
```

### Using JavaScript/Fetch

```javascript
const formData = new FormData();
formData.append('image', imageFile);
formData.append('mask', maskFile);
formData.append('algorithm', 'onnx');  // LaMa
formData.append('enhance', 'true');

const response = await fetch('http://localhost:8000/inpaint', {
    method: 'POST',
    body: formData
});

const blob = await response.blob();
const imageUrl = URL.createObjectURL(blob);

// Display result
document.getElementById('result').src = imageUrl;
```

---

## 🎓 Best Practices

### For Performance:
1. ✅ Enable `resize=true` for large images
2. ✅ Use Telea for small regions (faster)
3. ✅ Use LaMa only when quality is critical
4. ✅ Compress images before upload

### For Quality:
1. ✅ Use LaMa (`algorithm=onnx`) for best results
2. ✅ Enable `enhance=true` for post-processing
3. ✅ Use larger radius for complex textures
4. ✅ Expand mask edges for seamless blending

### For Security:
1. ✅ Keep `.env` file secure (never commit it)
2. ✅ Use environment variables in production
3. ✅ Monitor rate limiting logs
4. ✅ Regularly update dependencies

---

## 📈 Monitoring

### Check Logs

```bash
# View real-time logs
tail -f backend/logs/repaintai.log

# Search for errors
grep ERROR backend/logs/repaintai.log

# Check processing times
grep "Processing-Time" backend/logs/repaintai.log
```

### Monitor Resources

```bash
# Watch memory usage
watch -n 1 'ps aux | grep uvicorn'

# Monitor disk space (for models)
du -sh backend/app/models/
```

---

## 🚀 Production Deployment

For production, additional steps:

1. **Use a production ASGI server**:
```bash
pip install gunicorn
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker
```

2. **Set up reverse proxy** (Nginx):
```nginx
server {
    listen 80;
    server_name api.yourdomain.com;
    
    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

3. **Use Docker** (see docker-compose.yml)

4. **Set production environment**:
```bash
ENVIRONMENT=production
DEBUG=false
```

---

## ✅ Verification Checklist

Before going to production:

- [ ] LaMa model downloaded and working (`onnx_available: true`)
- [ ] Security fixes applied (rate limiting, file validation)
- [ ] Environment variables configured (.env file)
- [ ] CORS configured for production domain
- [ ] Logging working (check logs/ directory)
- [ ] Rate limiting tested
- [ ] File upload limits tested
- [ ] Memory management verified
- [ ] API documentation accessible (/docs)
- [ ] Frontend can connect to backend

---

## 🎉 You're All Set!

Your backend now has:
- ✅ **High-quality LaMa inpainting**
- ✅ **Enterprise-level security**
- ✅ **Production-ready configuration**
- ✅ **Proper error handling**
- ✅ **Resource management**

**Start the backend**:
```bash
cd backend
source .venv/bin/activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Access**:
- API: http://localhost:8000
- Docs: http://localhost:8000/docs

**Need help?** Check the detailed analysis in `BACKEND_ANALYSIS.md`

Happy inpainting! 🎨
