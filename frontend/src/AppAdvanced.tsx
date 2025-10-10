import { useState, useRef } from 'react'
import { Upload, Wand2, Download, RotateCcw, Info, Sparkles, Zap } from 'lucide-react'
import AdvancedMaskEditor from './components/AdvancedMaskEditor'
import ImageComparison from './components/ImageComparison'
import axios from 'axios'
import './App.css'
import './AppAdvanced.css'

const API_URL = 'http://localhost:8000'

interface Point {
  x: number
  y: number
}

function AppAdvanced() {
  const [originalFile, setOriginalFile] = useState<File | null>(null)
  const [originalURL, setOriginalURL] = useState<string | null>(null)
  const [inpaintedURL, setInpaintedURL] = useState<string | null>(null)
  const [isProcessing, setIsProcessing] = useState(false)
  const [processingTime, setProcessingTime] = useState<number | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [maskBlob, setMaskBlob] = useState<Blob | null>(null)
  const [clickPoints, setClickPoints] = useState<Point[]>([])
  const [textPrompt, setTextPrompt] = useState<string>('')
  const [useLama, setUseLama] = useState(true)
  const [usePoisson, setUsePoisson] = useState(true)
  const [expandPixels, setExpandPixels] = useState(10)

  const fileInputRef = useRef<HTMLInputElement>(null)

  const handleImageUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (file) {
      setOriginalFile(file)
      setOriginalURL(URL.createObjectURL(file))
      setInpaintedURL(null)
      setMaskBlob(null)
      setClickPoints([])
      setTextPrompt('')
      setError(null)
      setProcessingTime(null)
    }
  }

  const handleMaskExport = (blob: Blob) => {
    setMaskBlob(blob)
  }

  const handleClickPoints = (points: Point[]) => {
    setClickPoints(points)
  }

  const handleTextPrompt = (text: string) => {
    setTextPrompt(text)
  }

  const handleInpaint = async () => {
    if (!originalFile) {
      setError('Please upload an image')
      return
    }

    // Check if we have at least one input method
    if (!maskBlob && clickPoints.length === 0 && !textPrompt.trim()) {
      setError('Please provide a mask (draw, click points, or text prompt)')
      return
    }

    setIsProcessing(true)
    setError(null)
    setProcessingTime(null)

    try {
      const formData = new FormData()
      formData.append('image', originalFile)
      
      // Add mask if available
      if (maskBlob) {
        formData.append('mask', new File([maskBlob], 'mask.png', { type: 'image/png' }))
      }
      
      // Add click points if available
      if (clickPoints.length > 0) {
        formData.append('click_points', JSON.stringify(clickPoints))
      }
      
      // Add text prompt if available
      if (textPrompt.trim()) {
        formData.append('text_prompt', textPrompt.trim())
      }
      
      // Add settings
      formData.append('use_lama', useLama.toString())
      formData.append('use_poisson', usePoisson.toString())
      formData.append('expand_pixels', expandPixels.toString())

      const startTime = performance.now()
      const response = await axios.post(`${API_URL}/inpaint/advanced`, formData, {
        responseType: 'blob',
        headers: {
          'Content-Type': 'multipart/form-data'
        }
      })
      const endTime = performance.now()

      const url = URL.createObjectURL(response.data)
      setInpaintedURL(url)
      setProcessingTime((endTime - startTime) / 1000)
      
      // Get metadata from headers
      const maskSource = response.headers['x-mask-source']
      const inpaintMethod = response.headers['x-inpaint-method']
      console.log('Mask source:', maskSource)
      console.log('Inpaint method:', inpaintMethod)
      
    } catch (err: any) {
      console.error('Inpainting error:', err)
      setError(err.response?.data?.detail || 'Failed to process image. Please try again.')
    } finally {
      setIsProcessing(false)
    }
  }

  const handleReset = () => {
    setOriginalFile(null)
    setOriginalURL(null)
    setMaskBlob(null)
    setInpaintedURL(null)
    setClickPoints([])
    setTextPrompt('')
    setError(null)
    setProcessingTime(null)
    if (fileInputRef.current) {
      fileInputRef.current.value = ''
    }
  }

  const handleDownload = () => {
    if (inpaintedURL) {
      const a = document.createElement('a')
      a.href = inpaintedURL
      a.download = `repaintai_advanced_${Date.now()}.png`
      document.body.appendChild(a)
      a.click()
      document.body.removeChild(a)
    }
  }

  return (
    <div className="app">
      {/* Header */}
      <header className="header">
        <div className="header-content">
          <div className="logo">
            <Sparkles size={32} />
            <h1>
              <span className="text-gradient">RePaint</span>
              <span style={{ color: 'white' }}>AI</span>
            </h1>
            <span className="badge">Advanced</span>
          </div>
          <p className="tagline">AI-Powered Image Inpainting with SAM, Gemini & LaMa</p>
        </div>
      </header>

      {/* Main Content */}
      <main className="main-content">
        <div className="container">
          {/* Upload Section */}
          {!originalURL && (
            <div className="upload-section fade-in">
              <div className="upload-card glass shadow-large">
                <div className="upload-icon">
                  <Upload size={64} />
                </div>
                <h2>Upload Your Image</h2>
                <p>Select an image to remove unwanted objects or regions with AI</p>
                <input
                  ref={fileInputRef}
                  type="file"
                  accept="image/*"
                  onChange={handleImageUpload}
                  style={{ display: 'none' }}
                  id="file-input"
                />
                <label htmlFor="file-input" className="btn btn-primary btn-large">
                  <Upload size={20} />
                  Choose Image
                </label>
                <div className="upload-info">
                  <Info size={16} />
                  <span>Supports JPG, PNG, WebP • Max 10MB</span>
                </div>
                <div className="features-list">
                  <div className="feature-item">
                    <Zap size={16} />
                    <span>Click objects for AI segmentation</span>
                  </div>
                  <div className="feature-item">
                    <Sparkles size={16} />
                    <span>Describe what to remove with text</span>
                  </div>
                  <div className="feature-item">
                    <Wand2 size={16} />
                    <span>Professional-quality results</span>
                  </div>
                </div>
              </div>
            </div>
          )}

          {/* Editor Section */}
          {originalURL && !inpaintedURL && (
            <div className="editor-section fade-in">
              <div className="editor-grid-advanced">
                {/* Advanced Mask Editor */}
                <div className="editor-panel glass shadow-medium">
                  <div className="panel-header">
                    <h3>AI-Powered Mask Generation</h3>
                    <p>Choose your preferred method</p>
                  </div>
                  <AdvancedMaskEditor
                    imageSrc={originalURL}
                    onMaskExport={handleMaskExport}
                    onClickPoints={handleClickPoints}
                    onTextPrompt={handleTextPrompt}
                  />
                </div>

                {/* Settings Panel */}
                <div className="settings-panel-advanced glass shadow-medium">
                  <div className="settings-header">
                    <h3>Advanced Settings</h3>
                  </div>

                  <div className="setting-group">
                    <label className="toggle-label">
                      <input
                        type="checkbox"
                        checked={useLama}
                        onChange={(e) => setUseLama(e.target.checked)}
                        className="toggle-input"
                      />
                      <div className="toggle-switch"></div>
                      <div className="toggle-text">
                        <Sparkles size={16} />
                        <span>Use LaMa AI Model</span>
                      </div>
                    </label>
                    <p className="setting-hint">
                      {useLama ? 'Best quality (slower)' : 'OpenCV fallback (faster)'}
                    </p>
                  </div>

                  <div className="setting-group">
                    <label className="toggle-label">
                      <input
                        type="checkbox"
                        checked={usePoisson}
                        onChange={(e) => setUsePoisson(e.target.checked)}
                        className="toggle-input"
                      />
                      <div className="toggle-switch"></div>
                      <div className="toggle-text">
                        <Zap size={16} />
                        <span>Poisson Blending</span>
                      </div>
                    </label>
                    <p className="setting-hint">
                      Seamless integration of inpainted regions
                    </p>
                  </div>

                  <div className="setting-group">
                    <label className="setting-label">
                      Expand Mask: {expandPixels}px
                    </label>
                    <input
                      type="range"
                      min="0"
                      max="30"
                      value={expandPixels}
                      onChange={(e) => setExpandPixels(Number(e.target.value))}
                      className="setting-slider"
                    />
                    <div className="slider-labels">
                      <span>None</span>
                      <span>Large</span>
                    </div>
                    <p className="setting-hint">
                      Expand mask beyond detected boundaries
                    </p>
                  </div>

                  {/* Action Buttons */}
                  <div className="action-buttons">
                    <button
                      className="btn btn-primary btn-large"
                      onClick={handleInpaint}
                      disabled={isProcessing}
                    >
                      {isProcessing ? (
                        <>
                          <div className="spinner" />
                          Processing with AI...
                        </>
                      ) : (
                        <>
                          <Wand2 size={20} />
                          Inpaint Image
                        </>
                      )}
                    </button>

                    <button
                      className="btn btn-secondary"
                      onClick={handleReset}
                      disabled={isProcessing}
                    >
                      <RotateCcw size={20} />
                      Start Over
                    </button>
                  </div>

                  {error && (
                    <div className="alert alert-error slide-in">
                      {error}
                    </div>
                  )}
                </div>
              </div>
            </div>
          )}

          {/* Result Section */}
          {inpaintedURL && (
            <div className="result-section fade-in">
              <div className="result-header">
                <h2>✨ AI Inpainting Complete!</h2>
                {processingTime && (
                  <p className="processing-time">
                    Processed in {processingTime.toFixed(2)}s
                  </p>
                )}
              </div>

              <ImageComparison
                originalSrc={originalURL!}
                inpaintedSrc={inpaintedURL}
              />

              <div className="result-actions">
                <button
                  className="btn btn-success btn-large"
                  onClick={handleDownload}
                >
                  <Download size={20} />
                  Download Result
                </button>

                <button
                  className="btn btn-secondary"
                  onClick={handleReset}
                >
                  <RotateCcw size={20} />
                  Process Another Image
                </button>
              </div>
            </div>
          )}
        </div>
      </main>

      {/* Footer */}
      <footer className="footer">
        <p>Built with ❤️ using FastAPI, SAM, Gemini, LaMa & React</p>
        <p className="footer-tech">AI-powered • CPU-optimized • Privacy-first</p>
      </footer>
    </div>
  )
}

export default AppAdvanced
