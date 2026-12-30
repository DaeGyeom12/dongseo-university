// background.js
const rules = [
  // 기본적으로 광고 차단 비활성화, 필요 시 추가 가능
  // {
  //   "id": 1,
  //   "priority": 1,
  //   "action": { "type": "block" },
  //   "condition": { "urlFilter": "*doubleclick.net/*", "resourceTypes": ["script", "image"] }
  // }
];

chrome.runtime.onInstalled.addListener(() => {
  chrome.declarativeNetRequest.updateDynamicRules({
    removeRuleIds: rules.map(rule => rule.id),
    addRules: rules
  });
});