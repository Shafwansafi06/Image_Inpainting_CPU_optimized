import { useRef, useState, useEffect } from 'react'
import { Stage, Layer, Image as KonvaImage, Line, Circle } from 'react-konva'
import useImage from 'use-image'
import { MousePointer, Type, Paintbrush, Trash2, Sparkles, Wand2 } from 'lucide-react'
import './AdvancedMaskEditor.css'

interface Point {
  x: number
  y: number
}

interface AdvancedMaskEditorProps {
  imageSrc: string
  onMaskExport: (blob: Blob) => void
  onClickPoints: (points: Point[]) => void
  onTextPrompt: (text: string) => void
}

type MaskMode = 'draw' | 'click' | 'text'

export default function AdvancedMaskEditor({
  imageSrc,
  onMaskExport,
  onClickPoints,
  onTextPrompt
}: AdvancedMaskEditorProps) {
  const [image] = useImage(imageSrc)
  const [mode, setMode] = useState<MaskMode>('click')
  const [lines, setLines] = useState<any[]>([])
  const [clickPoints, setClickPoints] = useState<Point[]>([])
  const [textPrompt, setTextPrompt] = useState('')
  const [brushSize, setBrushSize] = useState(30)
  const [isDrawing, setIsDrawing] = useState(false)
  const [canvasSize, setCanvasSize] = useState({ width: 800, height: 600 })
  const [scale, setScale] = useState(1)
  
  const stageRef = useRef<any>(null)

  // Calculate canvas size based on image dimensions
  useEffect(() => {
    if (image) {
      const maxWidth = 800
      const maxHeight = 600
      const imgWidth = image.width
      const imgHeight = image.height

      let newWidth = imgWidth
      let newHeight = imgHeight
      let newScale = 1

      if (imgWidth > maxWidth || imgHeight > maxHeight) {
        const widthRatio = maxWidth / imgWidth
        const heightRatio = maxHeight / imgHeight
        newScale = Math.min(widthRatio, heightRatio)
        newWidth = imgWidth * newScale
        newHeight = imgHeight * newScale
      }

      setCanvasSize({ width: newWidth, height: newHeight })
      setScale(newScale)
    }
  }, [image])

  const handleStageClick = (e: any) => {
    if (mode === 'click') {
      const pos = e.target.getStage().getPointerPosition()
      const newPoints = [...clickPoints, { x: pos.x, y: pos.y }]
      setClickPoints(newPoints)
      
      // Convert to original image coordinates
      const originalPoints = newPoints.map(p => ({
        x: Math.round(p.x / scale),
        y: Math.round(p.y / scale)
      }))
      onClickPoints(originalPoints)
    }
  }

  const handleMouseDown = (e: any) => {
    if (mode !== 'draw') return
    setIsDrawing(true)
    const pos = e.target.getStage().getPointerPosition()
    setLines([...lines, { points: [pos.x, pos.y], brushSize }])
  }

  const handleMouseMove = (e: any) => {
    if (!isDrawing || mode !== 'draw') return

    const stage = e.target.getStage()
    const point = stage.getPointerPosition()
    
    const lastLine = lines[lines.length - 1]
    if (!lastLine) return

    const newLine = {
      ...lastLine,
      points: [...lastLine.points, point.x, point.y]
    }

    setLines([...lines.slice(0, -1), newLine])
  }

  const handleMouseUp = () => {
    setIsDrawing(false)
    if (mode === 'draw' && lines.length > 0) {
      exportDrawnMask()
    }
  }

  const handleClearPoints = () => {
    setClickPoints([])
    onClickPoints([])
  }

  const handleClearDrawing = () => {
    setLines([])
  }

  const handleTextSubmit = () => {
    if (textPrompt.trim()) {
      onTextPrompt(textPrompt.trim())
    }
  }

  const exportDrawnMask = () => {
    if (lines.length === 0) return

    const maskCanvas = document.createElement('canvas')
    maskCanvas.width = image?.width || canvasSize.width
    maskCanvas.height = image?.height || canvasSize.height
    const ctx = maskCanvas.getContext('2d')

    if (!ctx) return

    ctx.fillStyle = 'black'
    ctx.fillRect(0, 0, maskCanvas.width, maskCanvas.height)

    ctx.strokeStyle = 'white'
    ctx.lineCap = 'round'
    ctx.lineJoin = 'round'

    lines.forEach(line => {
      if (line.points.length < 2) return

      ctx.lineWidth = line.brushSize / scale
      ctx.beginPath()
      
      const scaledPoints = line.points.map((p: number, i: number) => 
        i % 2 === 0 ? p / scale : p / scale
      )

      ctx.moveTo(scaledPoints[0], scaledPoints[1])
      for (let i = 2; i < scaledPoints.length; i += 2) {
        ctx.lineTo(scaledPoints[i], scaledPoints[i + 1])
      }
      ctx.stroke()
    })

    maskCanvas.toBlob((blob) => {
      if (blob) {
        onMaskExport(blob)
      }
    }, 'image/png')
  }

  return (
    <div className="advanced-mask-editor">
      {/* Mode Selector */}
      <div className="mode-selector">
        <button
          className={`mode-btn ${mode === 'click' ? 'active' : ''}`}
          onClick={() => setMode('click')}
        >
          <MousePointer size={18} />
          Click to Select
        </button>
        <button
          className={`mode-btn ${mode === 'text' ? 'active' : ''}`}
          onClick={() => setMode('text')}
        >
          <Type size={18} />
          Text Prompt
        </button>
        <button
          className={`mode-btn ${mode === 'draw' ? 'active' : ''}`}
          onClick={() => setMode('draw')}
        >
          <Paintbrush size={18} />
          Draw Mask
        </button>
      </div>

      {/* Text Prompt Mode */}
      {mode === 'text' && (
        <div className="text-prompt-panel">
          <div className="prompt-header">
            <Sparkles size={20} />
            <h4>AI-Powered Mask Generation</h4>
          </div>
          <textarea
            className="prompt-input"
            placeholder="Describe what to remove (e.g., 'remove the watermark in the bottom right corner' or 'erase the person on the left')"
            value={textPrompt}
            onChange={(e) => setTextPrompt(e.target.value)}
            rows={3}
          />
          <button
            className="btn btn-primary"
            onClick={handleTextSubmit}
            disabled={!textPrompt.trim()}
          >
            <Wand2 size={18} />
            Generate Mask with AI
          </button>
          <p className="hint">
            💡 Be specific about location and what to remove for best results
          </p>
        </div>
      )}

      {/* Drawing Toolbar (for draw mode) */}
      {mode === 'draw' && (
        <div className="draw-toolbar">
          <div className="toolbar-group">
            <label className="toolbar-label">
              <Paintbrush size={16} />
              Brush Size: {brushSize}px
            </label>
            <input
              type="range"
              min="10"
              max="100"
              value={brushSize}
              onChange={(e) => setBrushSize(Number(e.target.value))}
              className="brush-slider"
            />
          </div>
          <button
            className="toolbar-btn"
            onClick={handleClearDrawing}
            disabled={lines.length === 0}
          >
            <Trash2 size={16} />
            Clear
          </button>
        </div>
      )}

      {/* Click Points Info */}
      {mode === 'click' && clickPoints.length > 0 && (
        <div className="click-info">
          <p>✓ {clickPoints.length} point{clickPoints.length > 1 ? 's' : ''} selected</p>
          <button className="btn-small" onClick={handleClearPoints}>
            <Trash2 size={14} />
            Clear Points
          </button>
        </div>
      )}

      {/* Canvas */}
      <div className="canvas-container">
        <Stage
          ref={stageRef}
          width={canvasSize.width}
          height={canvasSize.height}
          onClick={handleStageClick}
          onMouseDown={handleMouseDown}
          onMousemove={handleMouseMove}
          onMouseup={handleMouseUp}
          onMouseleave={handleMouseUp}
          className="konva-stage"
          style={{ cursor: mode === 'click' ? 'crosshair' : mode === 'draw' ? 'crosshair' : 'default' }}
        >
          <Layer>
            {image && (
              <KonvaImage
                image={image}
                width={canvasSize.width}
                height={canvasSize.height}
              />
            )}
            
            {/* Draw mode lines */}
            {mode === 'draw' && lines.map((line, i) => (
              <Line
                key={i}
                points={line.points}
                stroke="rgba(255, 50, 50, 0.6)"
                strokeWidth={line.brushSize}
                tension={0.5}
                lineCap="round"
                lineJoin="round"
              />
            ))}
            
            {/* Click mode points */}
            {mode === 'click' && clickPoints.map((point, i) => (
              <Circle
                key={i}
                x={point.x}
                y={point.y}
                radius={8}
                fill="#6366f1"
                stroke="white"
                strokeWidth={2}
              />
            ))}
          </Layer>
        </Stage>
      </div>

      {/* Instructions */}
      <div className="editor-instructions">
        {mode === 'click' && (
          <p>💡 Click on the object you want to remove. AI will detect and segment it automatically.</p>
        )}
        {mode === 'text' && (
          <p>💡 Describe what you want to remove and AI will find and mask it for you.</p>
        )}
        {mode === 'draw' && (
          <p>💡 Draw over the areas you want to remove with your mouse.</p>
        )}
      </div>
    </div>
  )
}
