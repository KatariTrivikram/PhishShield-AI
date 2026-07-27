/// <reference types="chrome" />
import type { AnalyzeResponse } from '../shared/api';

let bannerHost: HTMLElement | null = null;

function createBanner(result: AnalyzeResponse) {
  if (bannerHost) return; // Banner already exists

  bannerHost = document.createElement('div');
  bannerHost.id = 'phishshield-banner-host';
  // Use fixed positioning and extreme z-index on the host element itself
  bannerHost.style.position = 'fixed';
  bannerHost.style.top = '0';
  bannerHost.style.left = '0';
  bannerHost.style.width = '100%';
  bannerHost.style.zIndex = '2147483647';
  bannerHost.style.pointerEvents = 'none'; // let clicks pass through to page except on banner itself

  const shadow = bannerHost.attachShadow({ mode: 'closed' });

  const isPhishing = result.combined_risk_score > 0.7;
  const bgColor = isPhishing ? '#d32f2f' : '#f57c00';
  const title = isPhishing ? '🚨 Phishing Detected' : '⚠️ Suspicious Site';
  
  const factorsList = result.top_factors
    .slice(0, 2)
    .map(f => `<li>${f.feature.replace(/_/g, ' ')} (${f.value.toFixed(2)})</li>`)
    .join('');

  shadow.innerHTML = `
    <style>
      .banner-container {
        pointer-events: auto;
        background-color: ${bgColor};
        color: white;
        padding: 12px 24px;
        font-family: system-ui, -apple-system, sans-serif;
        box-shadow: 0 4px 6px rgba(0,0,0,0.3);
        display: flex;
        justify-content: space-between;
        align-items: center;
        font-size: 14px;
      }
      .banner-content {
        display: flex;
        align-items: center;
        gap: 16px;
      }
      .banner-title {
        font-weight: bold;
        font-size: 16px;
        margin: 0;
      }
      .banner-details {
        display: none;
        margin-top: 8px;
        background: rgba(0,0,0,0.2);
        padding: 8px;
        border-radius: 4px;
      }
      .banner-details ul {
        margin: 0;
        padding-left: 20px;
      }
      .banner-actions {
        display: flex;
        gap: 8px;
      }
      button {
        background: rgba(255,255,255,0.2);
        border: 1px solid rgba(255,255,255,0.4);
        color: white;
        padding: 6px 12px;
        border-radius: 4px;
        cursor: pointer;
        font-weight: 500;
        transition: background 0.2s;
      }
      button:hover {
        background: rgba(255,255,255,0.3);
      }
      button.btn-dismiss {
        background: transparent;
        border-color: transparent;
      }
      button.btn-dismiss:hover {
        background: rgba(0,0,0,0.1);
      }
    </style>
    <div class="banner-container">
      <div>
        <div class="banner-content">
          <p class="banner-title">${title} (Risk: ${Math.round(result.combined_risk_score * 100)}%)</p>
          <span style="opacity: 0.9">PhishShield AI recommends caution.</span>
        </div>
        <div class="banner-details" id="details-panel">
          Top Factors:
          <ul>${factorsList}</ul>
        </div>
      </div>
      <div class="banner-actions">
        <button id="btn-details">Details</button>
        <button id="btn-report">Report</button>
        <button id="btn-dismiss" class="btn-dismiss">✕ Dismiss</button>
      </div>
    </div>
  `;

  // Attach event listeners inside the shadow DOM
  const btnDetails = shadow.getElementById('btn-details');
  const detailsPanel = shadow.getElementById('details-panel');
  if (btnDetails && detailsPanel) {
    btnDetails.addEventListener('click', () => {
      const isHidden = detailsPanel.style.display === '' || detailsPanel.style.display === 'none';
      detailsPanel.style.display = isHidden ? 'block' : 'none';
    });
  }

  const btnDismiss = shadow.getElementById('btn-dismiss');
  if (btnDismiss) {
    btnDismiss.addEventListener('click', () => {
      if (bannerHost && bannerHost.parentNode) {
        bannerHost.parentNode.removeChild(bannerHost);
        bannerHost = null;
      }
    });
  }
  
  const btnReport = shadow.getElementById('btn-report');
  if (btnReport) {
    btnReport.addEventListener('click', () => {
      // Send a message to background or open the extension popup
      alert("Please click the PhishShield extension icon in your toolbar to report this site.");
    });
  }

  document.documentElement.appendChild(bannerHost);
}

// Listen for messages from the background script
chrome.runtime.onMessage.addListener((message) => {
  if (message.type === 'SHOW_BANNER' && message.payload) {
    createBanner(message.payload);
  }
});
