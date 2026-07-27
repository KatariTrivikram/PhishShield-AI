/// <reference types="chrome" />
import { analyzeUrl } from '../shared/api';




// Listen for tab updates
chrome.tabs.onUpdated.addListener(async (tabId, changeInfo, tab) => {
  if (changeInfo.status !== 'complete' || !tab.url) return;

  const url = tab.url;

  // Skip internal pages and localhost
  if (
    url.startsWith('chrome://') ||
    url.startsWith('about:') ||
    url.startsWith('http://localhost') ||
    url.startsWith('http://127.0.0.1')
  ) {
    return;
  }

  // Prevent duplicate runs via a processing flag in storage
  const procKey = `processing_${tabId}`;
  const procRes = await chrome.storage.local.get(procKey);
  if (procRes[procKey]) return;
  await chrome.storage.local.set({ [procKey]: true });

  try {
    console.log(`[Background] Analyzing ${url}`);
    const result = await analyzeUrl(url);
    
    if (result) {
      // Store in local storage per tab
      await chrome.storage.local.set({ [`tab_${tabId}`]: result });
      
      // Update badge
      let color = '#4caf50'; // green
      if (result.combined_risk_score > 0.7) color = '#f44336'; // red
      else if (result.combined_risk_score > 0.3) color = '#ff9800'; // amber
      
      chrome.action.setBadgeBackgroundColor({ tabId, color });
      chrome.action.setBadgeText({ tabId, text: ' ' });

      // Send to content script if risky
      if (result.combined_risk_score > 0.3) {
        chrome.tabs.sendMessage(tabId, { type: 'SHOW_BANNER', payload: result }).catch(() => {});
      }
    }
  } finally {
    await chrome.storage.local.remove(procKey);
  }
});

// Clean up when tabs are closed
chrome.tabs.onRemoved.addListener(async (tabId) => {
  await chrome.storage.local.remove([`tab_${tabId}`, `processing_${tabId}`]);
});

// Provide results to the popup when requested
chrome.runtime.onMessage.addListener((message, _sender, sendResponse) => {
  if (message.type === 'GET_CURRENT_TAB_RESULT') {
    chrome.tabs.query({ active: true, currentWindow: true }, (tabs) => {
      if (tabs.length > 0 && tabs[0].id) {
        const tabId = tabs[0].id;
        chrome.storage.local.get(`tab_${tabId}`, (data) => {
          sendResponse(data[`tab_${tabId}`] || null);
        });
      } else {
        sendResponse(null);
      }
    });
    return true; // Keep message channel open for async response
  }
});
