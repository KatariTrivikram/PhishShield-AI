/// <reference types="chrome" />
import { useEffect, useState } from 'react';
import { reportUrl, analyzeUrl } from '../shared/api';
import type { AnalyzeResponse } from '../shared/api';
import './App.css';

function App() {
  const [result, setResult] = useState<AnalyzeResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [currentUrl, setCurrentUrl] = useState('');
  
  // Reporting state
  const [showReportForm, setShowReportForm] = useState(false);
  const [reportDesc, setReportDesc] = useState('');
  const [reporting, setReporting] = useState(false);
  const [reportSuccess, setReportSuccess] = useState(false);

  useEffect(() => {
    // Get the current active tab
    chrome.tabs.query({ active: true, currentWindow: true }, (tabs) => {
      if (tabs.length > 0 && tabs[0].url) {
        setCurrentUrl(tabs[0].url);
      }
    });

    // Ask background script for the cached result of this tab
    chrome.runtime.sendMessage({ type: 'GET_CURRENT_TAB_RESULT' }, (response) => {
      setResult(response);
      setLoading(false);
    });
  }, []);

  const handleRescan = async () => {
    if (!currentUrl) return;
    setLoading(true);
    // Directly call the API bypassing background cache, or could just re-trigger background
    // We'll call the API to force a fresh analysis
    const freshResult = await analyzeUrl(currentUrl);
    setResult(freshResult);
    setLoading(false);
  };

  const handleReportSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!currentUrl) return;
    setReporting(true);
    const res = await reportUrl(currentUrl, reportDesc);
    setReporting(false);
    if (res) {
      setReportSuccess(true);
      setShowReportForm(false);
    } else {
      alert("Failed to submit report. Backend may be unreachable.");
    }
  };

  if (loading) {
    return <div className="popup-container">Loading PhishShield AI...</div>;
  }

  if (!result) {
    return (
      <div className="popup-container">
        <h3>PhishShield AI</h3>
        <p>No analysis data for this page.</p>
        <button onClick={handleRescan} className="btn-primary">Scan Page Now</button>
      </div>
    );
  }

  const riskScore = result.combined_risk_score;
  const isSuspicious = riskScore > 0.3 && riskScore <= 0.7;
  const isPhishing = riskScore > 0.7;

  let gaugeColor = '#4caf50';
  let statusText = 'Safe';
  if (isPhishing) {
    gaugeColor = '#f44336';
    statusText = 'Phishing';
  } else if (isSuspicious) {
    gaugeColor = '#ff9800';
    statusText = 'Suspicious';
  }

  const riskPercent = Math.round(result.combined_risk_score * 100);

  return (
    <div className="popup-container">
      <div className="header">
        <h2>PhishShield AI</h2>
        <div className="badge" style={{ backgroundColor: gaugeColor }}>
          {statusText}
        </div>
      </div>

      <div className="score-section">
        <div className="score-circle" style={{ borderColor: gaugeColor }}>
          <span>{riskPercent}%</span>
        </div>
        <p>Risk Score</p>
      </div>

      <div className="factors-section">
        <h4>Top Contributing Factors</h4>
        {result.top_factors.length === 0 ? (
          <p className="no-factors">No significant risk factors found.</p>
        ) : (
          <ul>
            {result.top_factors.map((f, i) => (
              <li key={i}>
                <span className="factor-name">{f.feature.replace(/_/g, ' ')}</span>
                <span className="factor-val">{f.value.toFixed(2)}</span>
              </li>
            ))}
          </ul>
        )}
      </div>

      <div className="meta-section">
        <small>Model v{result.model_version} • {result.cached ? 'Cached' : 'Fresh'} ({result.response_time_ms}ms)</small>
      </div>

      <div className="actions">
        <button onClick={handleRescan} className="btn-secondary">Re-scan</button>
        <button onClick={() => setShowReportForm(!showReportForm)} className="btn-primary">
          Report Site
        </button>
      </div>

      {reportSuccess && (
        <div className="report-success">Report submitted successfully!</div>
      )}

      {showReportForm && (
        <form onSubmit={handleReportSubmit} className="report-form">
          <h4>Report False Positive/Negative</h4>
          <input type="text" value={currentUrl} readOnly disabled className="input-field" />
          <textarea 
            placeholder="Why are you reporting this site?" 
            value={reportDesc}
            onChange={(e) => setReportDesc(e.target.value)}
            rows={3}
            className="input-field"
            required
          />
          <button type="submit" disabled={reporting} className="btn-primary btn-block">
            {reporting ? 'Submitting...' : 'Submit Report'}
          </button>
        </form>
      )}
    </div>
  );
}

export default App;
