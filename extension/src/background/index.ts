/// <reference types="chrome" />
import { analyzeUrl } from '../shared/api';
import type { AnalyzeResponse } from '../shared/api';

// In-memory cache for the current browser session
const tabResults = new Map<number, AnalyzeResponse>();
const processingTabs = new Set<number>();

// Listen for tab updates
chrome.tabs.onUpdated.addListener(async (tabId, changeInfo, tab) => {
  // Only trigger on complete page loads to avoid noisy intermediate states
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

  // Debounce/dedupe
  if (processingTabs.has(tabId)) return;
  processingTabs.add(tabId);

  try {
    console.log(`[Background] Analyzing ${url}`);
    const result = await analyzeUrl(url);
    
    if (result) {
      tabResults.set(tabId, result);
      
      // Update badge
      let color = '#4caf50'; // green
      if (result.combined_risk_score > 0.7) color = '#f44336'; // red
      else if (result.combined_risk_score > 0.3) color = '#ff9800'; // amber
      
      chrome.action.setBadgeBackgroundColor({ tabId, color });
      chrome.action.setBadgeText({ tabId, text: ' ' }); // just show color dot

      // Send to content script if risky
      if (result.combined_risk_score > 0.3) {
        // We use catch to swallow errors if content script isn't injected (e.g. Chrome Web Store pages)
        chrome.tabs.sendMessage(tabId, { type: 'SHOW_BANNER', payload: result }).catch(() => {});
      }
    }
  } finally {
    processingTabs.delete(tabId);
  }
});

// Clean up when tabs are closed
chrome.tabs.onRemoved.addListener((tabId) => {
  tabResults.delete(tabId);
  processingTabs.delete(tabId);
});

// Provide results to the popup when requested
chrome.runtime.onMessage.addListener((message, _sender, sendResponse) => {
  if (message.type === 'GET_CURRENT_TAB_RESULT') {
    // If request comes from popup, sender.tab is undefined, so we need the active tab
    chrome.tabs.query({ active: true, currentWindow: true }, (tabs) => {
      if (tabs.length > 0 && tabs[0].id) {
        sendResponse(tabResults.get(tabs[0].id));
      } else {
        sendResponse(null);
      }
    });
    return true; // Keep message channel open for async response
  }
});
