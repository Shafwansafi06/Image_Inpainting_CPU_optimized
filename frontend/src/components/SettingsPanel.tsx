import { Settings, Zap, Sparkles } from 'lucide-react'
import './SettingsPanel.css'

interface SettingsPanelProps {
  settings: {
    algorithm: string
    radius: number
    enhance: boolean
    resize: boolean
  }
  onSettingsChange: (settings: any) => void
}

const algorithms = [
  {
    id: 'telea',
    name: 'Telea (Fast)',
    description: 'Fast algorithm, best for small regions',
    icon: '⚡',
    speed: 'Fast'
  },
  {
    id: 'navier-stokes',
    name: 'Navier-Stokes',
    description: 'Better texture preservation',
    icon: '🎨',
    speed: 'Medium'
  }
]

export default function SettingsPanel({ settings, onSettingsChange }: SettingsPanelProps) {
  const updateSetting = (key: string, value: any) => {
    onSettingsChange({ ...settings, [key]: value })
  }

  return (
    <div className="settings-content">
      <div className="settings-header">
        <Settings size={24} />
        <h3>Settings</h3>
      </div>

      {/* Algorithm Selection */}
      <div className="setting-group">
        <label className="setting-label">Algorithm</label>
        <div className="algorithm-grid">
          {algorithms.map(algo => (
            <button
              key={algo.id}
              className={`algorithm-card ${settings.algorithm === algo.id ? 'active' : ''}`}
              onClick={() => updateSetting('algorithm', algo.id)}
            >
              <div className="algorithm-icon">{algo.icon}</div>
              <div className="algorithm-info">
                <div className="algorithm-name">{algo.name}</div>
                <div className="algorithm-desc">{algo.description}</div>
                <div className="algorithm-speed">
                  <Zap size={12} />
                  {algo.speed}
                </div>
              </div>
            </button>
          ))}
        </div>
      </div>

      {/* Radius Slider */}
      <div className="setting-group">
        <label className="setting-label">
          Inpainting Radius: {settings.radius}px
        </label>
        <input
          type="range"
          min="3"
          max="10"
          value={settings.radius}
          onChange={(e) => updateSetting('radius', Number(e.target.value))}
          className="setting-slider"
        />
        <div className="slider-labels">
          <span>Small</span>
          <span>Large</span>
        </div>
        <p className="setting-hint">
          Larger radius uses more surrounding context but is slower
        </p>
      </div>

      {/* Toggle Options */}
      <div className="setting-group">
        <label className="toggle-label">
          <input
            type="checkbox"
            checked={settings.enhance}
            onChange={(e) => updateSetting('enhance', e.target.checked)}
            className="toggle-input"
          />
          <div className="toggle-switch"></div>
          <div className="toggle-text">
            <Sparkles size={16} />
            <span>Auto-enhance result</span>
          </div>
        </label>
        <p className="setting-hint">
          Applies automatic color and contrast enhancement
        </p>
      </div>

      <div className="setting-group">
        <label className="toggle-label">
          <input
            type="checkbox"
            checked={settings.resize}
            onChange={(e) => updateSetting('resize', e.target.checked)}
            className="toggle-input"
          />
          <div className="toggle-switch"></div>
          <div className="toggle-text">
            <Zap size={16} />
            <span>Optimize for speed</span>
          </div>
        </label>
        <p className="setting-hint">
          Resize large images for faster processing
        </p>
      </div>
    </div>
  )
}
