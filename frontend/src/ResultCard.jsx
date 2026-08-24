const CLASS_STYLE = {
  Normal: { color: '#15803d', bg: '#dcfce7' },
  Suspect: { color: '#b45309', bg: '#fef3c7' },
  Pathological: { color: '#b91c1c', bg: '#fee2e2' },
}

export default function ResultCard({ result }) {
  if (!result) return null

  const style = CLASS_STYLE[result.prediction_label] || { color: '#334155', bg: '#f1f5f9' }

  return (
    <div className="result-card">
      <div
        className="result-banner"
        style={{ color: style.color, backgroundColor: style.bg }}
      >
        Predicted Fetal Health: <strong>{result.prediction_label}</strong>
      </div>

      <div className="result-section">
        <h4>Class Probabilities</h4>
        {Object.entries(result.probabilities).map(([label, prob]) => (
          <div className="prob-row" key={label}>
            <span className="prob-label">{label}</span>
            <div className="prob-bar-track">
              <div
                className="prob-bar-fill"
                style={{
                  width: `${prob * 100}%`,
                  backgroundColor: CLASS_STYLE[label]?.color || '#64748b',
                }}
              />
            </div>
            <span className="prob-value">{(prob * 100).toFixed(1)}%</span>
          </div>
        ))}
      </div>

      <div className="result-section">
        <h4>Top Contributing Factors</h4>
        <p className="hint-text">
          Ranked by how unusual each value is relative to the training data, weighted by
          the model's feature importance.
        </p>
        <ol className="contrib-list">
          {result.top_contributing_features.map((c) => (
            <li key={c.feature}>
              <strong>{c.feature.replace(/_/g, ' ')}</strong>: {c.value}{' '}
              <span className="hint-text">(typical avg. {c.typical_mean})</span>
            </li>
          ))}
        </ol>
      </div>
    </div>
  )
}
