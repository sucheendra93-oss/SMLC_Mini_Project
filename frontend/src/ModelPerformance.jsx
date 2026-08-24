import { useEffect, useState } from 'react'

export default function ModelPerformance() {
  const [info, setInfo] = useState(null)
  const [error, setError] = useState(null)

  useEffect(() => {
    fetch('/api/model-info')
      .then((res) => {
        if (!res.ok) throw new Error(`Server error (${res.status})`)
        return res.json()
      })
      .then(setInfo)
      .catch((err) => setError(err.message))
  }, [])

  if (error) return <p className="form-error">{error}</p>
  if (!info) return <p className="hint-text">Loading model info…</p>

  const { test_metrics: tm } = info

  return (
    <div className="performance-panel">
      <p>
        Best model selected by 5-fold cross-validation:{' '}
        <strong>{info.best_model}</strong>
      </p>

      <div className="metric-cards">
        <div className="metric-card">
          <span className="metric-value">{(tm.accuracy * 100).toFixed(1)}%</span>
          <span className="metric-label">Test Accuracy</span>
        </div>
        <div className="metric-card">
          <span className="metric-value">{(tm.f1_macro * 100).toFixed(1)}%</span>
          <span className="metric-label">Macro F1 (test)</span>
        </div>
        <div className="metric-card">
          <span className="metric-value">
            {Object.values(info.class_distribution).reduce((a, b) => a + b, 0)}
          </span>
          <span className="metric-label">Total Samples</span>
        </div>
      </div>

      <h4>Class Distribution (dataset is imbalanced — handled with class_weight="balanced")</h4>
      <div className="metric-cards">
        {Object.entries(info.class_distribution).map(([label, count]) => (
          <div className="metric-card" key={label}>
            <span className="metric-value">{count}</span>
            <span className="metric-label">{label}</span>
          </div>
        ))}
      </div>

      <h4>Per-Class Performance (test set)</h4>
      <table className="report-table">
        <thead>
          <tr>
            <th>Class</th>
            <th>Precision</th>
            <th>Recall</th>
            <th>F1-score</th>
            <th>Support</th>
          </tr>
        </thead>
        <tbody>
          {Object.entries(tm.classification_report)
            .filter(([k]) => !['accuracy', 'macro avg', 'weighted avg'].includes(k))
            .map(([label, m]) => (
              <tr key={label}>
                <td>{label}</td>
                <td>{m.precision.toFixed(2)}</td>
                <td>{m.recall.toFixed(2)}</td>
                <td>{m['f1-score'].toFixed(2)}</td>
                <td>{m.support}</td>
              </tr>
            ))}
        </tbody>
      </table>

      <div className="chart-grid">
        <div>
          <h4>Model Comparison (5-fold CV)</h4>
          <img src="/charts/model_comparison.png" alt="Model comparison chart" />
        </div>
        <div>
          <h4>Confusion Matrix (test set)</h4>
          <img src="/charts/confusion_matrix.png" alt="Confusion matrix" />
        </div>
      </div>
    </div>
  )
}
