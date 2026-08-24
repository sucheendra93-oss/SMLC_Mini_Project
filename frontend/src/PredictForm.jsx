import { useState } from 'react'
import { ALL_FIELDS, FEATURE_GROUPS, SAMPLE_CASES } from './features'

const emptyValues = () =>
  Object.fromEntries(ALL_FIELDS.map((f) => [f.name, '']))

export default function PredictForm({ onResult }) {
  const [values, setValues] = useState(emptyValues())
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  const handleChange = (name, value) => {
    setValues((prev) => ({ ...prev, [name]: value }))
  }

  const loadSample = (caseName) => {
    setValues(SAMPLE_CASES[caseName])
    setError(null)
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError(null)

    const payload = {}
    for (const field of ALL_FIELDS) {
      const raw = values[field.name]
      if (raw === '' || raw === null || Number.isNaN(Number(raw))) {
        setError(`Please fill in a valid number for "${field.label}".`)
        return
      }
      payload[field.name] = Number(raw)
    }

    setLoading(true)
    try {
      const res = await fetch('/api/predict', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      })
      if (!res.ok) throw new Error(`Server error (${res.status})`)
      const data = await res.json()
      onResult(data)
    } catch (err) {
      setError(err.message || 'Something went wrong while predicting.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <form className="predict-form" onSubmit={handleSubmit}>
      <div className="sample-bar">
        <span>Quick fill with a sample case:</span>
        {Object.keys(SAMPLE_CASES).map((name) => (
          <button
            type="button"
            key={name}
            className={`sample-btn sample-${name.toLowerCase()}`}
            onClick={() => loadSample(name)}
          >
            {name}
          </button>
        ))}
        <button type="button" className="sample-btn sample-clear" onClick={() => setValues(emptyValues())}>
          Clear
        </button>
      </div>

      {FEATURE_GROUPS.map((group) => (
        <fieldset key={group.title} className="field-group">
          <legend>{group.title}</legend>
          <div className="field-grid">
            {group.fields.map((field) => (
              <label key={field.name} className="field">
                <span className="field-label">
                  {field.label}
                  {field.unit ? <em> ({field.unit})</em> : null}
                </span>
                <input
                  type="number"
                  step="any"
                  value={values[field.name]}
                  onChange={(e) => handleChange(field.name, e.target.value)}
                  required
                />
              </label>
            ))}
          </div>
        </fieldset>
      ))}

      {error && <p className="form-error">{error}</p>}

      <button type="submit" className="submit-btn" disabled={loading}>
        {loading ? 'Predicting…' : 'Predict Fetal Health'}
      </button>
    </form>
  )
}
