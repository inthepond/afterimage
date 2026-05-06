// Afterimage Browser Extension — Background Service Worker

const AFTERIMAGE_API = "http://127.0.0.1:8000";

// Create context menu item
chrome.runtime.onInstalled.addListener(() => {
  chrome.contextMenus.create({
    id: "save-to-afterimage",
    title: "Save to Afterimage",
    contexts: ["image"],
  });
});

// Handle context menu clicks
chrome.contextMenus.onClicked.addListener(async (info, tab) => {
  if (info.menuItemId === "save-to-afterimage" && info.srcUrl) {
    try {
      const response = await fetch(`${AFTERIMAGE_API}/api/web-search/save`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          image_url: info.srcUrl,
          source_url: info.pageUrl || info.srcUrl,
          author: null,
          license: null,
          provider: "browser_extension",
        }),
      });

      if (response.ok) {
        const data = await response.json();
        // Show success notification (brief)
        chrome.action.setBadgeText({ text: "✓", tabId: tab.id });
        chrome.action.setBadgeBackgroundColor({ color: "#4CAF50", tabId: tab.id });
        setTimeout(() => {
          chrome.action.setBadgeText({ text: "", tabId: tab.id });
        }, 2000);
      } else {
        chrome.action.setBadgeText({ text: "!", tabId: tab.id });
        chrome.action.setBadgeBackgroundColor({ color: "#f44336", tabId: tab.id });
        setTimeout(() => {
          chrome.action.setBadgeText({ text: "", tabId: tab.id });
        }, 2000);
      }
    } catch (err) {
      console.error("Failed to save to Afterimage:", err);
      chrome.action.setBadgeText({ text: "!", tabId: tab.id });
      chrome.action.setBadgeBackgroundColor({ color: "#f44336", tabId: tab.id });
    }
  }
});
