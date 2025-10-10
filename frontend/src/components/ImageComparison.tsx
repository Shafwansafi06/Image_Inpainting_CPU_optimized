import { useState } from 'react'
import { ChevronLeft, ChevronRight } from 'lucide-react'
import './ImageComparison.css'

interface ImageComparisonProps {
  originalSrc: string
  inpaintedSrc: string
}

export default function ImageComparison({ originalSrc, inpaintedSrc }: ImageComparisonProps) {
  const [sliderPosition, setSliderPosition] = useState(50)
  const [isDragging, setIsDragging] = useState(false)

  const handleMouseDown = () => {
    setIsDragging(true)
  }

  const handleMouseUp = () => {
    setIsDragging(false)
  }

  const handleMouseMove = (e: React.MouseEvent<HTMLDivElement>) => {
    if (!isDragging) return

    const rect = e.currentTarget.getBoundingClientRect()
    const x = e.clientX - rect.left
    const percentage = (x / rect.width) * 100
    setSliderPosition(Math.max(0, Math.min(100, percentage)))
  }

  const handleTouchMove = (e: React.TouchEvent<HTMLDivElement>) => {
    if (!isDragging) return

    const rect = e.currentTarget.getBoundingClientRect()
    const x = e.touches[0].clientX - rect.left
    const percentage = (x / rect.width) * 100
    setSliderPosition(Math.max(0, Math.min(100, percentage)))
  }

  return (
    <div className="image-comparison-container">
      <div
        className="comparison-wrapper glass shadow-large"
        onMouseMove={handleMouseMove}
        onMouseUp={handleMouseUp}
        onMouseLeave={handleMouseUp}
        onTouchMove={handleTouchMove}
        onTouchEnd={handleMouseUp}
      >
        {/* Original Image */}
        <div className="comparison-image original">
          <img src={originalSrc} alt="Original" />
          <div className="image-label original-label">Original</div>
        </div>

        {/* Inpainted Image */}
        <div
          className="comparison-image inpainted"
          style={{ clipPath: `inset(0 ${100 - sliderPosition}% 0 0)` }}
        >
          <img src={inpaintedSrc} alt="Inpainted" />
          <div className="image-label inpainted-label">Inpainted</div>
        </div>

        {/* Slider */}
        <div
          className="comparison-slider"
          style={{ left: `${sliderPosition}%` }}
          onMouseDown={handleMouseDown}
          onTouchStart={() => setIsDragging(true)}
        >
          <div className="slider-line"></div>
          <div className="slider-handle">
            <ChevronLeft size={20} />
            <ChevronRight size={20} />
          </div>
        </div>
      </div>

      {/* Instructions */}
      <div className="comparison-instructions">
        <p>👆 Drag the slider to compare before and after</p>
      </div>
    </div>
  )
}
