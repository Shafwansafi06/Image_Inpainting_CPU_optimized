import { useRef, useState, useEffect } from 'react'
import { Stage, Layer, Image as KonvaImage, Line } from 'react-konva'
import useImage from 'use-image'
import { Paintbrush, Trash2 } from 'lucide-react'
import './CanvasEditor.css'

interface CanvasEditorProps {
  imageSrc: string
  onMaskExport: (blob: Blob) => void
}

interface LineType {
  points: number[]
  brushSize: number
}

export default function CanvasEditor({ imageSrc, onMaskExport }: CanvasEditorProps) {
  const [image] = useImage(imageSrc)
  const [lines, setLines] = useState<LineType[]>([])
  const [brushSize, setBrushSize] = useState(30)
  const [isDrawing, setIsDrawing] = useState(false)
  const [canvasSize, setCanvasSize] = useState({ width: 800, height: 600 })
  const [scale, setScale] = useState(1)
  
  const stageRef = useRef<any>(null)
  const maskStageRef = useRef<any>(null)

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

  const handleMouseDown = (e: any) => {
    setIsDrawing(true)
    const pos = e.target.getStage().getPointerPosition()
    setLines([...lines, { points: [pos.x, pos.y], brushSize }])
  }

  const handleMouseMove = (e: any) => {
    if (!isDrawing) return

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
  }

  const handleClear = () => {
    setLines([])
  }

  const exportMask = () => {
    if (!maskStageRef.current) return

    // Create a temporary canvas for the mask
    const maskCanvas = document.createElement('canvas')
    maskCanvas.width = image?.width || canvasSize.width
    maskCanvas.height = image?.height || canvasSize.height
    const ctx = maskCanvas.getContext('2d')

    if (!ctx) return

    // Fill with black background
    ctx.fillStyle = 'black'
    ctx.fillRect(0, 0, maskCanvas.width, maskCanvas.height)

    // Draw white lines (mask regions)
    ctx.strokeStyle = 'white'
    ctx.lineCap = 'round'
    ctx.lineJoin = 'round'

    lines.forEach(line => {
      if (line.points.length < 2) return

      ctx.lineWidth = line.brushSize / scale
      ctx.beginPath()
      
      // Scale points back to original image size
      const scaledPoints = line.points.map((p, i) => 
        i % 2 === 0 ? p / scale : p / scale
      )

      ctx.moveTo(scaledPoints[0], scaledPoints[1])
      for (let i = 2; i < scaledPoints.length; i += 2) {
        ctx.lineTo(scaledPoints[i], scaledPoints[i + 1])
      }
      ctx.stroke()
    })

    // Convert to blob
    maskCanvas.toBlob((blob) => {
      if (blob) {
        onMaskExport(blob)
      }
    }, 'image/png')
  }

  // Auto-export mask when lines change
  useEffect(() => {
    if (lines.length > 0) {
      exportMask()
    }
  }, [lines])

  return (
    <div className="canvas-editor">
      {/* Toolbar */}
      <div className="canvas-toolbar">
        <div className="toolbar-group">
          <label className="toolbar-label">
            <Paintbrush size={18} />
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

        <div className="toolbar-actions">
          <button
            className="toolbar-btn"
            onClick={handleClear}
            disabled={lines.length === 0}
            title="Clear mask"
          >
            <Trash2 size={18} />
            Clear
          </button>
        </div>
      </div>

      {/* Canvas */}
      <div className="canvas-container">
        <Stage
          ref={stageRef}
          width={canvasSize.width}
          height={canvasSize.height}
          onMouseDown={handleMouseDown}
          onMousemove={handleMouseMove}
          onMouseup={handleMouseUp}
          onMouseleave={handleMouseUp}
          className="konva-stage"
        >
          <Layer>
            {image && (
              <KonvaImage
                image={image}
                width={canvasSize.width}
                height={canvasSize.height}
              />
            )}
            {lines.map((line, i) => (
              <Line
                key={i}
                points={line.points}
                stroke="rgba(255, 50, 50, 0.6)"
                strokeWidth={line.brushSize}
                tension={0.5}
                lineCap="round"
                lineJoin="round"
                globalCompositeOperation="source-over"
              />
            ))}
          </Layer>
        </Stage>

        {/* Hidden mask stage for export */}
        <div style={{ display: 'none' }}>
          <Stage
            ref={maskStageRef}
            width={image?.width || canvasSize.width}
            height={image?.height || canvasSize.height}
          >
            <Layer>
              {lines.map((line, i) => (
                <Line
                  key={i}
                  points={line.points}
                  stroke="white"
                  strokeWidth={line.brushSize}
                  tension={0.5}
                  lineCap="round"
                  lineJoin="round"
                />
              ))}
            </Layer>
          </Stage>
        </div>
      </div>

      {/* Instructions */}
      <div className="canvas-instructions">
        <p>💡 Click and drag to paint over areas you want to remove</p>
        {lines.length > 0 && (
          <p className="success-text">✓ Mask created with {lines.length} stroke{lines.length > 1 ? 's' : ''}</p>
        )}
      </div>
    </div>
  )
}
