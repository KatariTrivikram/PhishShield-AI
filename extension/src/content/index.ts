/// <reference types="chrome" />
import type { AnalyzeResponse } from '../shared/api';

let overlayHost: HTMLElement | null = null;
let shadow: ShadowRoot | null = null;

function createOverlay() {
  if (overlayHost) return;

  overlayHost = document.createElement('div');
  overlayHost.style.position = 'fixed';
  overlayHost.style.top = '0';
  overlayHost.style.left = '0';
  overlayHost.style.width = '100vw';
  overlayHost.style.height = '100vh';
  overlayHost.style.zIndex = '2147483647';
  overlayHost.style.pointerEvents = 'auto'; // Block interaction with underlying page

  shadow = overlayHost.attachShadow({ mode: 'closed' });

  const container = document.createElement('div');
  container.id = 'phishshield-container';
  container.innerHTML = `
    <style>
      :host {
        all: initial;
      }
      #phishshield-container {
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        width: 100%;
        height: 100%;
        background-color: #ffffff;
        color: #333333;
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
        text-align: center;
        box-sizing: border-box;
        padding: 20px;
      }
      h1 {
        font-size: 2.5rem;
        margin-bottom: 20px;
        color: #2196f3;
      }
      p {
        font-size: 1.2rem;
        margin-bottom: 30px;
        color: #555555;
        max-width: 600px;
      }
      .spinner {
        border: 4px solid rgba(0, 0, 0, 0.1);
        width: 48px;
        height: 48px;
        border-radius: 50%;
        border-left-color: #2196f3;
        animation: spin 1s linear infinite;
        margin-bottom: 20px;
      }
      @keyframes spin {
        0% { transform: rotate(0deg); }
        100% { transform: rotate(360deg); }
      }
      .malicious h1 {
        color: #d32f2f;
      }
      .factors {
        background: #fdf2f2;
        padding: 20px;
        border-radius: 8px;
        border: 1px solid #ffcdd2;
        margin-bottom: 30px;
        text-align: left;
        width: 100%;
        max-width: 600px;
      }
      .factors ul {
        margin: 0;
        padding-left: 20px;
        color: #b71c1c;
      }
      .buttons {
        display: flex;
        gap: 15px;
        justify-content: center;
        margin-top: 20px;
      }
      button {
        padding: 12px 24px;
        font-size: 1.1rem;
        border: none;
        border-radius: 6px;
        cursor: pointer;
        font-weight: bold;
        transition: opacity 0.2s;
      }
      button:hover {
        opacity: 0.9;
      }
      .btn-safe {
        background-color: #2196f3;
        color: white;
      }
      .btn-danger {
        background-color: transparent;
        color: #757575;
        text-decoration: underline;
        font-size: 0.9rem;
      }
    </style>
    <div class="spinner" id="spinner"></div>
    <h1 id="title">Checking this site's safety...</h1>
    <p id="desc">PhishShield AI is analyzing the page to protect you.</p>
    <div id="danger-content" style="display: none;"></div>
  `;

  shadow.appendChild(container);
  
  if (document.documentElement) {
    document.documentElement.appendChild(overlayHost);
  } else {
    // Fallback if documentElement isn't ready
    document.addEventListener('DOMContentLoaded', () => {
      document.documentElement.appendChild(overlayHost!);
    });
  }
}

function removeOverlay() {
  if (overlayHost && overlayHost.parentNode) {
    overlayHost.parentNode.removeChild(overlayHost);
    overlayHost = null;
    shadow = null;
  }
}

function showDangerousSite(result: AnalyzeResponse) {
  if (!shadow) return;
  const container = shadow.getElementById('phishshield-container');
  if (!container) return;

  container.classList.add('malicious');
  
  const spinner = shadow.getElementById('spinner');
  if (spinner) spinner.style.display = 'none';

  const title = shadow.getElementById('title');
  if (title) title.innerText = '🚨 Dangerous Site Blocked';

  const desc = shadow.getElementById('desc');
  if (desc) desc.innerText = 'PhishShield AI has determined this site is highly likely to be a phishing or malware site. Your personal information, passwords, and crypto assets may be at risk if you proceed.';

  const dangerContent = shadow.getElementById('danger-content');
  if (dangerContent) {
    dangerContent.style.display = 'block';
    
    // Format top factors
    const factorsList = result.top_factors
      .slice(0, 3)
      .map((f) => `<li>${f.feature.replace(/_/g, ' ')}</li>`)
      .join('');

    dangerContent.innerHTML = `
      <div class="factors">
        <strong>Risk Score:</strong> ${Math.round(result.combined_risk_score * 100)}%<br/><br/>
        <strong>Why was this blocked?</strong>
        <ul>
          ${factorsList}
        </ul>
      </div>
      <div class="buttons">
        <button class="btn-safe" id="btn-back">Back to safety</button>
        <button class="btn-danger" id="btn-proceed">Proceed anyway (unsafe)</button>
      </div>
    `;

    const btnBack = shadow.getElementById('btn-back');
    if (btnBack) {
      btnBack.addEventListener('click', () => {
        window.history.back();
        // Fallback if no history
        setTimeout(() => {
          window.location.href = 'chrome://newtab/';
        }, 100);
      });
    }

    const btnProceed = shadow.getElementById('btn-proceed');
    if (btnProceed) {
      btnProceed.addEventListener('click', () => {
        if (confirm('Are you absolutely sure you want to proceed? PhishShield AI strongly recommends leaving this page.')) {
          removeOverlay();
        }
      });
    }
  }
}
function showPassiveBanner(result: AnalyzeResponse) {
  if (overlayHost && overlayHost.parentNode) {
    overlayHost.parentNode.removeChild(overlayHost);
    overlayHost = null;
    shadow = null;
  }

  const bannerHost = document.createElement('div');
  bannerHost.style.position = 'fixed';
  bannerHost.style.top = '0';
  bannerHost.style.left = '0';
  bannerHost.style.width = '100vw';
  bannerHost.style.zIndex = '2147483647';
  bannerHost.style.pointerEvents = 'none';

  const bannerShadow = bannerHost.attachShadow({ mode: 'closed' });

  const banner = document.createElement('div');
  banner.style.backgroundColor = '#fff3cd';
  banner.style.color = '#856404';
  banner.style.borderBottom = '1px solid #ffeeba';
  banner.style.padding = '12px 20px';
  banner.style.fontFamily = 'system-ui, -apple-system, sans-serif';
  banner.style.fontSize = '14px';
  banner.style.display = 'flex';
  banner.style.justifyContent = 'space-between';
  banner.style.alignItems = 'center';
  banner.style.pointerEvents = 'auto';
  banner.style.boxShadow = '0 2px 4px rgba(0,0,0,0.1)';

  banner.innerHTML = `
    <div>
      <strong>⚠️ Suspicious Site Detected</strong>
      <span style="margin-left: 10px;">Risk Score: ${Math.round(result.combined_risk_score * 100)}%. Proceed with caution.</span>
    </div>
    <button style="background:none; border:none; cursor:pointer; font-size:16px; color:#856404;">&times;</button>
  `;

  const closeBtn = banner.querySelector('button');
  if (closeBtn) {
    closeBtn.addEventListener('click', () => {
      if (bannerHost.parentNode) bannerHost.parentNode.removeChild(bannerHost);
    });
  }

  bannerShadow.appendChild(banner);
  document.documentElement.appendChild(bannerHost);
}

// 1. Instantly inject the loading overlay at document_start
createOverlay();

// 2. Request analysis for this tab immediately
chrome.runtime.sendMessage({ type: 'ANALYZE_CURRENT_TAB' }, (result: AnalyzeResponse | null) => {
  if (chrome.runtime.lastError) {
    // Fail open if background script is missing or errors out
    removeOverlay();
    return;
  }

  if (!result) {
    // Fail open on any backend failure or skipped URL
    removeOverlay();
    return;
  }

  if (result.combined_risk_score > 0.85 && result.ml_verdict === 'phishing') {
    // High-confidence phishing
    showDangerousSite(result);
  } else if (result.combined_risk_score > 0.3) {
    // Middle suspicious range
    showPassiveBanner(result);
  } else {
    // Safe
    removeOverlay();
  }
});

