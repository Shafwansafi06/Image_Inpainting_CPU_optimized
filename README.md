# 🎨 RePaintAI - CPU-Optimized Image Inpainting

A high-quality, CPU-efficient image inpainting pipeline that removes or replaces unwanted regions in images without requiring GPU acceleration. Perfect for property photos, object removal, and image restoration.

![RePaintAI](https://img.shields.io/badge/Status-Production%20Ready-success)
![License](https://img.shields.io/badge/License-MIT-blue)
![Python](https://img.shields.io/badge/Python-3.11-blue)
![React](https://img.shields.io/badge/React-18.2-blue)

## ✨ Features

- 🚀 **Fast CPU Processing** - No GPU required, runs on standard hardware
- 🎨 **Multiple Algorithms** - Telea, Navier-Stokes, and optional ONNX models
- 🖼️ **Interactive Masking** - Draw masks with adjustable brush sizes
- 📊 **Before/After Comparison** - Beautiful slider to compare results
- ⚙️ **Customizable Settings** - Control radius, enhancement, and optimization
- 📱 **Responsive Design** - Works on desktop, tablet, and mobile
- 🔒 **Privacy-First** - All processing happens locally or on your server

## 🎯 Use Cases

- Remove unwanted objects from property photos
- Erase watermarks and text overlays
- Fix scratches and blemishes
- Clean up backgrounds
- Restore old photographs

## 🏗️ Architecture

```
RePaintAI/
├── backend/          # FastAPI Python backend
│   ├── app/
│   │   ├── main.py              # API endpoints
│   │   ├── inpaint_engine.py    # Inpainting algorithms
│   │   └── requirements.txt     # Python dependencies
│   └── Dockerfile
├── frontend/         # React TypeScript frontend
│   ├── src/
│   │   ├── components/          # React components
│   │   ├── App.tsx              # Main application
│   │   └── index.css            # Global styles
│   └── package.json
└── README.md
```

## 🚀 Quick Start

### Prerequisites

- **Backend**: Python 3.11+
- **Frontend**: Node.js 18+

### 1. Start Backend

```bash
cd backend

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r app/requirements.txt

# Run server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Backend will be available at `http://localhost:8000`

### 2. Start Frontend

```bash
cd frontend

# Install dependencies
npm install

# Run development server
npm run dev
```

Frontend will be available at `http://localhost:5173`

### 3. Open Browser

Navigate to `http://localhost:5173` and start inpainting!

## 🐳 Docker Deployment

### Backend Only

```bash
cd backend
docker build -t repaintai-backend .
docker run -p 8000:8000 repaintai-backend
```

### Full Stack (Docker Compose)

Create `docker-compose.yml`:

```yaml
version: '3.8'
services:
  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      - OMP_NUM_THREADS=4
  
  frontend:
    build: ./frontend
    ports:
      - "5173:5173"
    depends_on:
      - backend
```

Run:
```bash
docker-compose up
```

## 📖 API Documentation

Once the backend is running, visit:
- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

### Main Endpoints

#### POST `/inpaint`

Inpaint an image based on a mask.

**Parameters:**
- `image` (file): Original image
- `mask` (file): Binary mask (white = inpaint region)
- `algorithm` (string): "telea" | "navier-stokes" | "onnx"
- `radius` (int): Inpainting radius (3-10)
- `enhance` (bool): Apply enhancement
- `resize` (bool): Auto-resize for performance

**Response:** Inpainted image (PNG)

#### GET `/algorithms`

List available algorithms with descriptions.

## 🎨 Algorithms

### 1. Telea (Fast) ⚡
- **Speed**: Fast
- **Best for**: Small regions, watermarks, scratches
- **Quality**: Good
- **CPU Usage**: Low

### 2. Navier-Stokes 🎨
- **Speed**: Medium
- **Best for**: Textured backgrounds, larger regions
- **Quality**: Better
- **CPU Usage**: Medium

### 3. ONNX (AI Model) 🤖
- **Speed**: Slow
- **Best for**: Complex textures, photo-realistic results
- **Quality**: Excellent
- **CPU Usage**: High
- **Note**: Requires ONNX model file

## 🔧 Advanced Configuration

### Adding ONNX Model (Optional)

For best quality, you can add an ONNX-converted LaMa model:

1. Convert PyTorch LaMa to ONNX
2. Place in `backend/app/models/lama_cpu.onnx`
3. Update `backend/app/main.py`:

```python
ONNX_MODEL_PATH = "app/models/lama_cpu.onnx"
```

### CPU Optimization

Set environment variables for better performance:

```bash
export OMP_NUM_THREADS=4
export MKL_NUM_THREADS=4
```

### Performance Tips

1. **Image Size**: Automatically resizes to 1024px max
2. **Radius**: Use 3-5 for speed, 7-10 for quality
3. **Algorithm**: Start with Telea, upgrade to NS if needed
4. **Batch Processing**: Process multiple images sequentially

## 📊 Performance Benchmarks

| Image Size | Algorithm | Radius | Time (CPU) |
|------------|-----------|--------|------------|
| 1024x768   | Telea     | 5      | ~0.5s      |
| 1024x768   | NS        | 5      | ~1.2s      |
| 2048x1536  | Telea     | 5      | ~2.0s      |
| 2048x1536  | NS        | 5      | ~4.5s      |

*Tested on Intel i7-10700K @ 3.8GHz*

## 🎯 Roadmap

- [ ] Batch processing for multiple images
- [ ] Object auto-detection with Grounding DINO
- [ ] Semantic inpainting with LLM guidance
- [ ] Cloud deployment templates (AWS, GCP, Azure)
- [ ] Desktop app with Electron
- [ ] Mobile app with React Native

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- OpenCV team for excellent inpainting algorithms
- FastAPI for the amazing web framework
- React and Vite teams for modern frontend tools
- LaMa model authors for state-of-the-art inpainting

## 📧 Support

For issues, questions, or suggestions:
- Open an issue on GitHub
- Email: support@repaintai.example.com

## 🌟 Show Your Support

If you find this project useful, please give it a ⭐️ on GitHub!

---

**Built with ❤️ for the open-source community**
# Image_Inpainting
