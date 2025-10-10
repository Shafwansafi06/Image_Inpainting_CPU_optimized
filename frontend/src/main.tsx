import React from 'react'
import ReactDOM from 'react-dom/client'
import App from './App.tsx'
import AppAdvanced from './AppAdvanced.tsx'
import './index.css'

// Check URL parameter to determine which version to use
// Default to advanced version (use ?basic=true for basic version)
const urlParams = new URLSearchParams(window.location.search)
const useBasic = urlParams.get('basic') === 'true'

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    {useBasic ? <App /> : <AppAdvanced />}
  </React.StrictMode>,
)
