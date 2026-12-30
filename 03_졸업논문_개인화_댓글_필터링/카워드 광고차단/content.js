// content.js
function blockAds() {
  const adSelectors = [
    'div[id*="ad"]',
    'div[class*="ad"]',
    'iframe[src*="ads"]',
    'script[src*="ads"]',
    '.banner-ad',
    '.popup-ad'
  ];

  chrome.storage.sync.get(['allowedKeywords'], (result) => {
    const blockedKeywords = result.allowedKeywords || [];

    adSelectors.forEach(selector => {
      const ads = document.querySelectorAll(selector);
      ads.forEach(ad => {
        const adContent = (ad.textContent || '').toLowerCase() + (ad.src || '').toLowerCase();
        const shouldBlock = blockedKeywords.some(keyword => 
          adContent.includes(keyword.toLowerCase())
        );
        if (shouldBlock) {
          ad.style.display = 'none';
        } else {
          ad.style.display = '';
        }
      });
    });
  });
}

chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
  const adSelectors = [
    'div[id*="ad"]',
    'div[class*="ad"]',
    'iframe[src*="ads"]',
    'script[src*="ads"]',
    '.banner-ad',
    '.popup-ad'
  ];

  chrome.storage.sync.get(['allowedKeywords'], (result) => {
    const blockedKeywords = result.allowedKeywords || [];

    if (message.action === "getAdStatus") {
      let blockedCount = 0;
      let allowedCount = 0;

      adSelectors.forEach(selector => {
        const ads = document.querySelectorAll(selector);
        ads.forEach(ad => {
          const adContent = (ad.textContent || '').toLowerCase() + (ad.src || '').toLowerCase();
          const shouldBlock = blockedKeywords.some(keyword => 
            adContent.includes(keyword.toLowerCase())
          );
          if (shouldBlock) {
            blockedCount++;
          } else {
            allowedCount++;
          }
        });
      });

      sendResponse({ blocked: blockedCount, allowed: allowedCount });
    } else if (message.action === "getAdList") {
      const ads = [];
      adSelectors.forEach(selector => {
        const elements = document.querySelectorAll(selector);
        elements.forEach(ad => {
          const adContent = (ad.textContent || '').trim() || (ad.src || '');
          if (adContent) {
            ads.push({ content: adContent });
          }
        });
      });
      sendResponse({ ads });
    }
  });
  return true; // 비동기 응답
});

window.addEventListener('load', blockAds);
setInterval(blockAds, 1000);