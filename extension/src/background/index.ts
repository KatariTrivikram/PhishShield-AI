/// <reference types="chrome" />
import { analyzeUrl } from '../shared/api';




async function runAnalysis(tabId: number, url: string) {
  // Skip internal pages and localhost
  if (
    url.startsWith('chrome://') ||
    url.startsWith('about:') ||
    url.startsWith('http://localhost') ||
    url.startsWith('http://127.0.0.1')
  ) {
    return null;
  }

  // Prevent duplicate runs
  const procKey = `processing_${tabId}`;
  const procRes = await chrome.storage.local.get(procKey);
  if (procRes[procKey]) {
    // If already processing, wait a bit and return the stored result? 
    // For simplicity, we just fetch from storage
    const cached = await chrome.storage.local.get(`tab_${tabId}`);
    return cached[`tab_${tabId}`] || null;
  }
  await chrome.storage.local.set({ [procKey]: true });

  try {
    console.log(`[Background] Analyzing ${url}`);
    const result = await analyzeUrl(url);
    
    if (result) {
      await chrome.storage.local.set({ [`tab_${tabId}`]: result });
      
      let color = '#4caf50'; 
      if (result.combined_risk_score > 0.7) color = '#f44336'; 
      else if (result.combined_risk_score > 0.3) color = '#ff9800'; 
      
      chrome.action.setBadgeBackgroundColor({ tabId, color });
      chrome.action.setBadgeText({ tabId, text: ' ' });
    }
    return result;
  } finally {
    await chrome.storage.local.remove(procKey);
  }
}

// Listen for tab updates
chrome.tabs.onUpdated.addListener(async (tabId, changeInfo, tab) => {
  if (changeInfo.status !== 'complete' || !tab.url) return;
  const result = await runAnalysis(tabId, tab.url);
  if (result && result.combined_risk_score > 0.3) {
    chrome.tabs.sendMessage(tabId, { type: 'SHOW_BANNER', payload: result }).catch(() => {});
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

  if (message.type === 'ANALYZE_CURRENT_TAB') {
    if (_sender.tab && _sender.tab.id && _sender.tab.url) {
      runAnalysis(_sender.tab.id, _sender.tab.url).then((result) => {
        sendResponse(result);
      });
      return true;
    }
    sendResponse(null);
  }
});
