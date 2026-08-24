import { useState } from 'react'
import './App.css'
import PredictForm from './PredictForm'
import ResultCard from './ResultCard'
import ModelPerformance from './ModelPerformance'

export default function App() {
  const [tab, setTab] = useState('predict')
  const [result, setResult] = useState(null)

  return (
    <div className="app">
      <header className="app-header">
        <h1>Fetal Health Classification</h1>
        <p>Predicting fetal wellbeing from Cardiotocogram (CTG) exam data</p>
      </header>

      <nav className="tabs">
        <button
          className={tab === 'predict' ? 'tab active' : 'tab'}
          onClick={() => setTab('predict')}
        >
          Predict
        </button>
        <button
          className={tab === 'performance' ? 'tab active' : 'tab'}
          onClick={() => setTab('performance')}
        >
          Model Performance
        </button>
      </nav>

      <main className="app-main">
        {tab === 'predict' && (
          <div className="predict-layout">
            <PredictForm onResult={setResult} />
            <ResultCard result={result} />
          </div>
        )}
        {tab === 'performance' && <ModelPerformance />}
      </main>

      <footer className="app-footer">
        Mini Project — Supervised ML Classification (UX25CS635A)
      </footer>
    </div>
  )
}
