# 🎨 Image Inpainting Pipeline - Visual Architecture

## 📊 System Flow Diagram

```
┌─────────────────────────────────────────────────────────────────────────┐
│                           USER INTERFACE                                 │
│                                                                          │
│  [Upload Image] → [Draw Mask / Click Points / Text Prompt] → [Process] │
└────────────────────────────┬────────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                         FASTAPI BACKEND                                  │
│                                                                          │
│  ┌─────────────────────────────────────────────────────────────────┐  │
│  │                   INPUT VALIDATION LAYER                         │  │
│  │  • File size check (max 50MB)                                   │  │
│  │  • File type validation (PNG/JPG/WEBP)                          │  │
│  │  • Image dimension limits (max 8192px)                          │  │
│  │  • Rate limiting (10 req/min)                                   │  │
│  └─────────────────────┬───────────────────────────────────────────┘  │
│                        │                                                │
│                        ▼                                                │
│  ┌─────────────────────────────────────────────────────────────────┐  │
│  │                   MASK GENERATION STAGE                          │  │
│  │                                                                  │  │
│  │  ┌──────────────┐     ┌──────────────┐     ┌──────────────┐   │  │
│  │  │   Manual     │     │     SAM      │     │    Gemini    │   │  │
│  │  │   Drawing    │     │  Segmenter   │     │      AI      │   │  │
│  │  └──────┬───────┘     └──────┬───────┘     └──────┬───────┘   │  │
│  │         │                    │                     │            │  │
│  │         │ User drew mask     │ Clicked points     │ Text desc  │  │
│  │         └────────────────────┼─────────────────────┘            │  │
│  │                              ▼                                  │  │
│  │                    ┌─────────────────┐                         │  │
│  │                    │  Combined Mask  │                         │  │
│  │                    │  (Binary Image) │                         │  │
│  │                    └────────┬────────┘                         │  │
│  │                             │                                  │  │
│  │                             │ Expand mask edges                │  │
│  │                             │ Smooth boundaries                │  │
│  │                             ▼                                  │  │
│  │                    ┌─────────────────┐                         │  │
│  │                    │  Refined Mask   │                         │  │
│  │                    └────────┬────────┘                         │  │
│  └─────────────────────────────┼─────────────────────────────────┘  │
│                                │                                      │
│                                ▼                                      │
│  ┌─────────────────────────────────────────────────────────────────┐  │
│  │                   INPAINTING STAGE                               │  │
│  │                                                                  │  │
│  │  Option 1: LaMa ONNX (AI-based)                                 │  │
│  │  ┌──────────────────────────────────────────────────────┐      │  │
│  │  │ 1. Preprocess (normalize, pad to 8x)                │      │  │
│  │  │ 2. ONNX inference (neural network)                   │      │  │
│  │  │ 3. Postprocess (denormalize, crop)                   │      │  │
│  │  └──────────────────────────────────────────────────────┘      │  │
│  │                                                                  │  │
│  │  Option 2: OpenCV Algorithms (CPU-optimized)                    │  │
│  │  ┌──────────────────────────────────────────────────────┐      │  │
│  │  │ • Telea (fast, good for small regions)              │      │  │
│  │  │ • Navier-Stokes (better texture preservation)        │      │  │
│  │  └──────────────────────────────────────────────────────┘      │  │
│  │                                                                  │  │
│  └─────────────────────────────┬───────────────────────────────────┘  │
│                                │                                      │
│                                ▼                                      │
│  ┌─────────────────────────────────────────────────────────────────┐  │
│  │                   POST-PROCESSING STAGE                          │  │
│  │                                                                  │  │
│  │  1. Poisson Blending                                            │  │
│  │     └─> Seamless integration with original image                │  │
│  │                                                                  │  │
│  │  2. Bilateral Filtering                                         │  │
│  │     └─> Smooth inpainted region                                 │  │
│  │                                                                  │  │
│  │  3. CLAHE Enhancement                                           │  │
│  │     └─> Improve contrast/color                                  │  │
│  │                                                                  │  │
│  └─────────────────────────────┬───────────────────────────────────┘  │
│                                │                                      │
│                                ▼                                      │
│                    ┌────────────────────┐                             │
│                    │   Final Result     │                             │
│                    │   (PNG Image)      │                             │
│                    └────────────────────┘                             │
│                                                                        │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 🔄 Request Flow with Security

```
Client Request
     │
     ├──> [CORS Check]
     │       │
     │       ├─✅ Allowed origin → Continue
     │       └─❌ Blocked origin → 403 Forbidden
     │
     ├──> [Rate Limiter]
     │       │
     │       ├─✅ Under limit → Continue
     │       └─❌ Over limit → 429 Too Many Requests
     │
     ├──> [File Validation]
     │       │
     │       ├─> Size check (max 50MB)
     │       ├─> Type check (image/png, image/jpeg)
     │       └─> Dimension check (max 8192x8192)
     │
     ├──> [Input Validation]
     │       │
     │       ├─> Algorithm: telea|navier-stokes|onnx
     │       ├─> Radius: 3-20
     │       └─> Expand: 0-50
     │
     ├──> [Processing]
     │       │
     │       ├─> Decode image
     │       ├─> Generate/load mask
     │       ├─> Inpaint
     │       └─> Encode result
     │
     └──> [Response]
             │
             ├─✅ Success → 200 + PNG image
             ├─❌ Client error → 400 Bad Request
             ├─❌ Server error → 500 Internal Error
             └─❌ Timeout → 504 Gateway Timeout
```

---

## 🧩 Component Dependencies

```
main.py / main_advanced.py
    │
    ├──> security_patches.py
    │       ├──> validate_upload()
    │       ├──> validate_image_dimensions()
    │       ├──> managed_image_processing()
    │       └──> SecureAPIKeyHandler
    │
    ├──> inpaint_engine.py
    │       ├──> InpaintEngine
    │       │       ├──> inpaint_telea()
    │       │       ├──> inpaint_navier_stokes()
    │       │       └──> inpaint_onnx()
    │       ├──> resize_for_performance()
    │       └──> upscale_result()
    │
    ├──> sam_segmentation.py
    │       ├──> SAMSegmenter
    │       │       ├──> segment_from_points()
    │       │       └──> segment_from_box()
    │       ├──> expand_mask()
    │       └──> combine_masks()
    │
    ├──> gemini_intelligence.py
    │       ├──> GeminiMaskIntelligence
    │       │       ├──> analyze_image()
    │       │       ├──> get_mask_instructions()
    │       │       └──> refine_mask_with_context()
    │       └──> create_mask_from_instructions()
    │
    └──> lama_inpainting.py
            ├──> LaMaInpainter
            │       └──> inpaint()
            ├──> poisson_blend()
            ├──> alpha_blend()
            └──> enhance_result()
```

---

## 📦 Data Flow Through Pipeline

```
┌─────────────┐
│ Input Image │ (e.g., 2048x1536 RGB)
└──────┬──────┘
       │
       ├──> Validation
       │       └─> Dimensions OK? File size OK?
       │
       ├──> Resize (optional)
       │       └─> 1024x768 (for performance)
       │
       ▼
┌─────────────┐
│ Input Mask  │ (same size, grayscale)
└──────┬──────┘
       │
       ├──> Preprocessing
       │       ├─> Convert to binary (0 or 255)
       │       ├─> Expand edges (+10px)
       │       └─> Smooth boundaries
       │
       ▼
┌─────────────────────────────┐
│ Inpainting Algorithm        │
│ (LaMa or OpenCV)            │
└──────┬──────────────────────┘
       │
       ├──> LaMa ONNX Path:
       │       ├─> Normalize to [0,1]
       │       ├─> Pad to multiple of 8
       │       ├─> Concatenate [image, mask]
       │       ├─> Neural network inference
       │       ├─> Denormalize
       │       └─> Remove padding
       │
       └──> OpenCV Path:
               ├─> cv2.inpaint(image, mask, radius, TELEA)
               └─> OR cv2.inpaint(image, mask, radius, NS)
       │
       ▼
┌─────────────────────────────┐
│ Inpainted Result            │ (same size as input)
└──────┬──────────────────────┘
       │
       ├──> Poisson Blending
       │       └─> cv2.seamlessClone(result, original, mask)
       │
       ├──> Enhancement
       │       ├─> Bilateral filter (smooth)
       │       └─> CLAHE (contrast)
       │
       ├──> Upscale (if resized)
       │       └─> Back to 2048x1536
       │
       ▼
┌─────────────┐
│ Final Image │ (PNG, ready to download)
└─────────────┘
```

---

## 🎯 AI Model Integration

```
┌──────────────────────────────────────────────────────────┐
│                    SAM (Segment Anything)                 │
│                                                           │
│  Input: Image + Click Points [(x1,y1), (x2,y2), ...]    │
│                                                           │
│  Process:                                                 │
│  1. Convert BGR → RGB                                    │
│  2. Set image in predictor                               │
│  3. Predict masks from points                            │
│  4. Select best mask (highest score)                     │
│  5. Convert to binary (0 or 255)                         │
│                                                           │
│  Output: Binary mask highlighting selected object        │
│                                                           │
│  Fallback: If SAM unavailable, create circular masks     │
│                                                           │
└──────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────┐
│                    Gemini (Google AI)                     │
│                                                           │
│  Input: Image + Text Prompt ("remove watermark")         │
│                                                           │
│  Process:                                                 │
│  1. Analyze image content                                │
│  2. Parse user intent from text                          │
│  3. Generate mask instructions (JSON)                    │
│     {                                                     │
│       "target": "watermark",                             │
│       "location": {"coords": [x1,y1,x2,y2]},            │
│       "expand_pixels": 12                                │
│     }                                                     │
│  4. Create mask from instructions                        │
│                                                           │
│  Output: Binary mask based on AI understanding           │
│                                                           │
│  Fallback: If Gemini unavailable, use manual mask        │
│                                                           │
└──────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────┐
│                    LaMa (Large Mask)                      │
│                                                           │
│  Input: Image + Mask (both as tensors)                   │
│                                                           │
│  Process:                                                 │
│  1. Normalize image to [0,1]                             │
│  2. Pad to multiple of 8                                 │
│  3. Concatenate [image (3ch), mask (1ch)] → 4 channels  │
│  4. ONNX inference (neural network)                      │
│  5. Denormalize output                                   │
│  6. Remove padding                                       │
│                                                           │
│  Output: Inpainted image (high quality)                  │
│                                                           │
│  Fallback: If LaMa unavailable, use OpenCV Telea         │
│                                                           │
└──────────────────────────────────────────────────────────┘
```

---

## 🔐 Security Layers

```
                    ┌─────────────────┐
                    │   User Request  │
                    └────────┬────────┘
                             │
                    ┌────────▼────────┐
                    │  Layer 1: CORS  │
                    │  Origin check   │
                    └────────┬────────┘
                             │
                    ┌────────▼────────────┐
                    │  Layer 2: Rate      │
                    │  Limit check        │
                    └────────┬────────────┘
                             │
                    ┌────────▼────────────┐
                    │  Layer 3: File      │
                    │  Size validation    │
                    └────────┬────────────┘
                             │
                    ┌────────▼────────────┐
                    │  Layer 4: File      │
                    │  Type validation    │
                    └────────┬────────────┘
                             │
                    ┌────────▼────────────┐
                    │  Layer 5: Image     │
                    │  Dimension check    │
                    └────────┬────────────┘
                             │
                    ┌────────▼────────────┐
                    │  Layer 6: Input     │
                    │  Parameter check    │
                    └────────┬────────────┘
                             │
                    ┌────────▼────────────┐
                    │  Layer 7: Memory    │
                    │  Management         │
                    └────────┬────────────┘
                             │
                    ┌────────▼────────────┐
                    │  Layer 8: Timeout   │
                    │  Protection         │
                    └────────┬────────────┘
                             │
                    ┌────────▼────────────┐
                    │   Process Request   │
                    └─────────────────────┘
```

---

## 📈 Performance Characteristics

```
Operation                Time        Bottleneck         Optimization
─────────────────────────────────────────────────────────────────────
SAM Segmentation         2-5s        CPU compute        • Cache results
                                                        • Batch requests
                                                        • Use GPU if available

Gemini API Call          1-3s        Network latency    • Async calls
                                                        • Timeout limits
                                                        • Cache responses

LaMa ONNX Inference      3-8s        ONNX runtime       • Resize input
                                                        • Use optimized build
                                                        • Quantize model

OpenCV Inpainting        0.5-2s      Algorithm          • Reduce radius
                                                        • Resize image
                                                        • Parallel processing

Poisson Blending         0.2-0.5s    Image size         • Process smaller
                                                        • Use alpha blend

Total Pipeline           5-15s       Combined           • Parallel stages
                                                        • Caching
                                                        • Background jobs
```

---

## 🎓 Algorithm Comparison

```
┌─────────────────────────────────────────────────────────────────┐
│                    Inpainting Algorithms                         │
└─────────────────────────────────────────────────────────────────┘

Telea (Fast Marching Method)
────────────────────────────
Speed:      ████████░░ (8/10 - Fast)
Quality:    ██████░░░░ (6/10 - Good for small regions)
Best for:   Small holes, scratches, watermarks
Worst for:  Large regions, complex textures

Navier-Stokes (Fluid Dynamics)
─────────────────────────────
Speed:      ██████░░░░ (6/10 - Medium)
Quality:    ████████░░ (8/10 - Better textures)
Best for:   Textured backgrounds, medium regions
Worst for:  Very large areas, sharp edges

LaMa ONNX (Neural Network)
──────────────────────────
Speed:      ████░░░░░░ (4/10 - Slow on CPU)
Quality:    ██████████ (10/10 - Photorealistic)
Best for:   Large regions, complex scenes, faces
Worst for:  Real-time processing, simple tasks

Recommended Strategy:
───────────────────
IF mask_size < 100px²:
    USE Telea (fast, good enough)
ELSE IF mask_size < 1000px²:
    USE Navier-Stokes (balanced)
ELSE:
    USE LaMa (best quality)
```

---

## 🛠️ Tools & Technologies

```
┌─────────────────────────────────────────────────────────┐
│                   Technology Stack                       │
└─────────────────────────────────────────────────────────┘

Backend
───────
• FastAPI 0.109+         - Modern async web framework
• Uvicorn               - ASGI server
• OpenCV 4.9+           - Computer vision library
• NumPy 1.26+           - Array operations
• ONNX Runtime 1.17+    - Neural network inference
• Torch 2.0+            - PyTorch (for SAM)
• Segment Anything 1.0+ - Meta's SAM model
• Google GenAI 0.3+     - Gemini API client
• SciPy 1.11+           - Scientific computing
• Pillow 10.2+          - Image I/O
• Python-dotenv         - Environment variables

Frontend
────────
• React 18.2            - UI framework
• TypeScript            - Type-safe JavaScript
• Vite                  - Build tool
• Konva                 - Canvas library
• Axios                 - HTTP client
• Lucide React          - Icons

Infrastructure
─────────────
• Docker                - Containerization
• Docker Compose        - Multi-container orchestration
• Nginx (optional)      - Reverse proxy
• Redis (optional)      - Caching & rate limiting

Development
───────────
• Git                   - Version control
• pytest                - Testing
• black                 - Code formatting
• mypy                  - Type checking
• ESLint                - JS/TS linting
```

---

## 📊 Current vs Fixed Architecture

```
BEFORE (Current)                    AFTER (With Fixes)
─────────────────                   ──────────────────

┌──────────────┐                    ┌──────────────┐
│   Request    │                    │   Request    │
└──────┬───────┘                    └──────┬───────┘
       │                                   │
       ├─ No validation                    ├─✅ CORS check
       ├─ No rate limit                    ├─✅ Rate limit (10/min)
       ├─ No size check                    ├─✅ Size limit (50MB)
       │                                   ├─✅ Type validation
       ▼                                   ├─✅ Dimension check
┌──────────────┐                           │
│  Processing  │                           ▼
│  (Unsafe)    │                    ┌──────────────┐
└──────┬───────┘                    │  Processing  │
       │                            │  (Secure)    │
       ├─ Memory leaks              └──────┬───────┘
       ├─ No timeouts                      │
       ├─ Poor errors                      ├─✅ Memory cleanup
       │                                   ├─✅ Timeout (30s)
       ▼                                   ├─✅ Safe errors
┌──────────────┐                           ├─✅ Proper logging
│   Response   │                           │
└──────────────┘                           ▼
                                    ┌──────────────┐
Security: ⚠️ 4/10                   │   Response   │
Reliability: 6/10                   └──────────────┘

                                    Security: ✅ 9/10
                                    Reliability: ✅ 9/10
```

---

*This visual guide complements the technical analysis in BACKEND_ANALYSIS.md*
