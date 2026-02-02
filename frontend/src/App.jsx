import { useState } from 'react'

function App() {
  const [target, setTarget] = useState('')
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)

  const handleScan = async () => {
    if (!target) return
    setLoading(true)
    try {
      const res = await fetch('http://localhost:8000/scan', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ target })
      })
      const data = await res.json()
      setResult(data)
    } catch (err) {
      alert('Error: ' + err.message)
    }
    setLoading(false)
  }

  return (
    <div style={{ padding: '40px', maxWidth: '600px', margin: '0 auto', fontFamily: 'Arial' }}>
      <h1 style={{ color: '#2563eb' }}>🕵️ Shadow Scanner</h1>
      <p>AI-Powered Security Reconnaissance</p>
      
      <div style={{ marginTop: '20px' }}>
        <input
          type="text"
          value={target}
          onChange={(e) => setTarget(e.target.value)}
          placeholder="Enter domain (e.g., google.com)"
          style={{ 
            width: '70%', 
            padding: '10px', 
            fontSize: '16px',
            borderRadius: '5px',
            border: '1px solid #ccc'
          }}
        />
        <button 
          onClick={handleScan}
          disabled={loading}
          style={{
            width: '28%',
            padding: '10px',
            marginLeft: '2%',
            fontSize: '16px',
            backgroundColor: '#2563eb',
            color: 'white',
            border: 'none',
            borderRadius: '5px',
            cursor: loading ? 'not-allowed' : 'pointer'
          }}
        >
          {loading ? 'Scanning...' : 'Scan'}
        </button>
      </div>

      {result && (
        <div style={{ 
          marginTop: '30px', 
          padding: '20px', 
          backgroundColor: '#f3f4f6',
          borderRadius: '10px',
          borderLeft: '5px solid #2563eb'
        }}>
          <h2>Results for {result.target}</h2>
          <p><strong>Shadow Score:</strong> {result.shadow_score}/1000</p>
          <p><strong>Risk Level:</strong> {result.risk_level}</p>
          <p><strong>Analysis:</strong> {result.message}</p>
          <div style={{ marginTop: '15px' }}>
            <h4>Recommendations:</h4>
            <ul>
              {result.recommendations?.map((rec, i) => (
                <li key={i}>{rec}</li>
              ))}
            </ul>
          </div>
        </div>
      )}
    </div>
  )
}

export default App