import { useState, useRef } from 'react'
import { Upload, Wand2, Download, RotateCcw, Info, Sparkles } from 'lucide-react'
import CanvasEditor from './components/CanvasEditor'
import ImageComparison from './components/ImageComparison.tsx'
import SettingsPanel from './components/SettingsPanel.tsx'
import axios from 'axios'
import './App.css'

const API_URL = 'http://localhost:8000'

interface Settings {
  algorithm: string
  radius: number
  enhance: boolean
  resize: boolean
}

function App() {
  const [originalFile, setOriginalFile] = useState<File | null>(null)
  const [originalURL, setOriginalURL] = useState<string | null>(null)
  const [maskBlob, setMaskBlob] = useState<Blob | null>(null)
  const [inpaintedURL, setInpaintedURL] = useState<string | null>(null)
  const [isProcessing, setIsProcessing] = useState(false)
  const [processingTime, setProcessingTime] = useState<number | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [settings, setSettings] = useState<Settings>({
    algorithm: 'telea',
    radius: 5,
    enhance: true,
    resize: true
  })

  const fileInputRef = useRef<HTMLInputElement>(null)

  const handleImageUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (file) {
      setOriginalFile(file)
      setOriginalURL(URL.createObjectURL(file))
      setInpaintedURL(null)
      setMaskBlob(null)
      setError(null)
      setProcessingTime(null)
    }
  }

  const handleMaskExport = (blob: Blob) => {
    setMaskBlob(blob)
  }

  const handleInpaint = async () => {
    if (!originalFile || !maskBlob) {
      setError('Please upload an image and draw a mask')
      return
    }

    setIsProcessing(true)
    setError(null)
    setProcessingTime(null)

    try {
      const formData = new FormData()
      formData.append('image', originalFile)
      formData.append('mask', new File([maskBlob], 'mask.png', { type: 'image/png' }))
      formData.append('algorithm', settings.algorithm)
      formData.append('radius', settings.radius.toString())
      formData.append('enhance', settings.enhance.toString())
      formData.append('resize', settings.resize.toString())

      const startTime = performance.now()
      const response = await axios.post(`${API_URL}/inpaint`, formData, {
        responseType: 'blob',
        headers: {
          'Content-Type': 'multipart/form-data'
        }
      })
      const endTime = performance.now()

      const url = URL.createObjectURL(response.data)
      setInpaintedURL(url)
      setProcessingTime((endTime - startTime) / 1000)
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
      a.download = `repaintai_${Date.now()}.png`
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
          </div>
          <p className="tagline">CPU-Optimized Image Inpainting & Restoration</p>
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
                <p>Select an image to remove unwanted objects or regions</p>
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
              </div>
            </div>
          )}

          {/* Editor Section */}
          {originalURL && !inpaintedURL && (
            <div className="editor-section fade-in">
              <div className="editor-grid">
                {/* Canvas Editor */}
                <div className="editor-panel glass shadow-medium">
                  <div className="panel-header">
                    <h3>Draw Mask</h3>
                    <p>Paint over areas you want to remove</p>
                  </div>
                  <CanvasEditor
                    imageSrc={originalURL}
                    onMaskExport={handleMaskExport}
                  />
                </div>

                {/* Settings Panel */}
                <div className="settings-panel glass shadow-medium">
                  <SettingsPanel
                    settings={settings}
                    onSettingsChange={setSettings}
                  />

                  {/* Action Buttons */}
                  <div className="action-buttons">
                    <button
                      className="btn btn-primary btn-large"
                      onClick={handleInpaint}
                      disabled={!maskBlob || isProcessing}
                    >
                      {isProcessing ? (
                        <>
                          <div className="spinner" />
                          Processing...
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
                <h2>✨ Inpainting Complete!</h2>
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
        <p>Built with ❤️ using FastAPI, OpenCV & React</p>
        <p className="footer-tech">CPU-optimized • No GPU required • Privacy-first</p>
      </footer>
    </div>
  )
}

export default App
