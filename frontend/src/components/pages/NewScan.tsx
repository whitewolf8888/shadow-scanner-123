import React, { useState } from 'react';
import api from './services/api';
import { Shield, AlertTriangle, Loader2, TrendingUp, DollarSign } from 'lucide-react';

export default function NewScan() {
  const [target, setTarget] = useState('');
  const [result, setResult] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [usage, setUsage] = useState<any>(null);

  const handleScan = async () => {
    setLoading(true);
    try {
      const res = await api.post('/scan/', { target });
      setResult(res.data);
      setUsage(res.data.usage);
    } catch (err: any) {
      if (err.response?.data?.detail?.upgrade_url) {
        alert('Upgrade required for more scans!');
        window.location.href = '/pricing';
      }
    }
    setLoading(false);
  };

  return (
    <div className="max-w-4xl mx-auto p-6">
      <h1 className="text-3xl font-bold mb-2">New Shadow Scan</h1>
      <p className="text-gray-500 mb-6">Enter target to analyze attack surface</p>
      
      {usage && (
        <div className="bg-blue-50 p-4 rounded-lg mb-6 flex justify-between items-center">
          <span className="text-sm text-blue-800">
            Used {usage.used} of {usage.limit} scans today
          </span>
          <a href="/pricing" className="text-sm text-blue-600 hover:underline">
            Upgrade for more
          </a>
        </div>
      )}

      <div className="flex gap-4 mb-8">
        <input
          type="text"
          value={target}
          onChange={(e) => setTarget(e.target.value)}
          placeholder="example.com or 8.8.8.8"
          className="flex-1 p-3 border rounded-lg"
        />
        <button
          onClick={handleScan}
          disabled={loading || !target}
          className="bg-blue-600 text-white px-6 py-3 rounded-lg hover:bg-blue-700 disabled:opacity-50 flex items-center"
        >
          {loading ? <Loader2 className="animate-spin mr-2" /> : null}
          Start Scan
        </button>
      </div>

      {result && (
        <div className="space-y-6">
          {/* Score Card */}
          <div className={`p-6 rounded-lg border-2 ${
            result.risk_level === 'CRITICAL' ? 'bg-red-50 border-red-500' :
            result.risk_level === 'HIGH' ? 'bg-orange-50 border-orange-500' :
            result.risk_level === 'MEDIUM' ? 'bg-yellow-50 border-yellow-500' :
            'bg-green-50 border-green-500'
          }`}>
            <div className="flex justify-between items-start">
              <div>
                <h2 className="text-2xl font-bold">{result.risk_level} RISK</h2>
                <p className="text-4xl font-bold mt-2">{result.shadow_score}<span className="text-lg text-gray-500">/1000</span></p>
              </div>
              {result.diff_alert && (
                <div className="bg-white px-4 py-2 rounded-lg shadow">
                  <span className="flex items-center text-red-600 font-bold">
                    <TrendingUp className="w-4 h-4 mr-1" />
                    Changes Detected!
                  </span>
                </div>
              )}
            </div>
            <p className="mt-4 text-gray-700">{result.executive_summary}</p>
          </div>

          {/* Business Impact - Premium Feature */}
          <div className="bg-purple-50 p-6 rounded-lg border border-purple-200">
            <h3 className="font-bold text-purple-900 flex items-center">
              <DollarSign className="w-5 h-5 mr-2" />
              Business Impact Analysis
            </h3>
            <p className="mt-2 text-purple-800">{result.business_impact}</p>
          </div>

          {/* Recommendations */}
          <div className="bg-white p-6 rounded-lg shadow">
            <h3 className="font-bold mb-4">Recommended Actions</h3>
            <ul className="space-y-2">
              {result.recommendations.map((rec: string, idx: number) => (
                <li key={idx} className="flex items-start">
                  <Shield className="w-5 h-5 text-green-500 mr-2 mt-0.5" />
                  <span>{rec}</span>
                </li>
              ))}
            </ul>
          </div>
        </div>
      )}
    </div>
  );
}