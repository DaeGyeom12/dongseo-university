// popup.js
function initializePopup() {
  // 컨텍스트 유효성 체크
  if (!chrome.runtime || !chrome.runtime.id) {
    console.error("Extension context invalidated. Please reload the popup.");
    document.body.innerHTML = "<p>확장 프로그램을 새로고침하세요.</p>";
    return;
  }

  const saveButton = document.getElementById('saveButton');
  const keywordInput = document.getElementById('keywordInput');
  const toggleAdList = document.getElementById('toggleAdList');

  // 이벤트 리스너 안전하게 추가
  saveButton.addEventListener('click', () => {
    const keyword = keywordInput.value.trim();
    if (keyword) {
      saveKeyword(keyword);
    }
  });

  toggleAdList.addEventListener('click', () => {
    const adList = document.getElementById('adList');
    if (adList) {
      adList.style.display = adList.style.display === 'block' ? 'none' : 'block';
      toggleAdList.textContent = adList.style.display === 'block' ? '광고 목록 접기' : '인식된 광고 더보기';
    }
  });

  // 초기화 함수 호출
  displayKeywords();
  updateAdStatus();
  displayAdList();
}

// 키워드 저장 함수
function saveKeyword(keyword) {
  if (!chrome.runtime.id) return; // 컨텍스트 무효화 시 실행 중지
  chrome.storage.sync.get(['allowedKeywords'], (result) => {
    const keywords = result.allowedKeywords || [];
    if (!keywords.includes(keyword)) {
      keywords.push(keyword);
      chrome.storage.sync.set({ allowedKeywords: keywords }, () => {
        console.log("차단 키워드 저장:", keywords);
        displayKeywords();
        document.getElementById('keywordInput').value = '';
        updateAdStatus();
        displayAdList();
      });
    }
  });
}

function displayKeywords() {
  if (!chrome.runtime.id) return;
  chrome.storage.sync.get(['allowedKeywords'], (result) => {
    const keywords = result.allowedKeywords || [];
    const list = document.getElementById('keywordList');
    if (!list) return; // DOM 요소가 없으면 중지
    list.innerHTML = keywords
      .map((keyword, index) => `
        <div class="keyword-item">
          <span>${keyword}</span>
          <button class="delete-btn" data-index="${index}">삭제</button>
        </div>
      `)
      .join('');

    document.querySelectorAll('.delete-btn').forEach(button => {
      button.addEventListener('click', () => {
        const index = parseInt(button.getAttribute('data-index'));
        deleteKeyword(index);
      });
    });
  });
}

function deleteKeyword(index) {
  if (!chrome.runtime.id) return;
  chrome.storage.sync.get(['allowedKeywords'], (result) => {
    const keywords = result.allowedKeywords || [];
    keywords.splice(index, 1);
    chrome.storage.sync.set({ allowedKeywords: keywords }, () => {
      console.log("차단 키워드 삭제 후:", keywords);
      displayKeywords();
      updateAdStatus();
      displayAdList();
    });
  });
}

function updateAdStatus() {
  if (!chrome.runtime.id) return;
  chrome.tabs.query({ active: true, currentWindow: true }, (tabs) => {
    if (tabs[0]) {
      chrome.tabs.sendMessage(tabs[0].id, { action: "getAdStatus" }, (response) => {
        const statusDiv = document.getElementById('adStatus');
        if (!statusDiv) return;
        if (chrome.runtime.lastError || !response) {
          statusDiv.textContent = "현재 페이지 광고 상태: 확인 불가";
        } else {
          statusDiv.textContent = `현재 페이지 광고 상태: ${response.blocked}개 차단, ${response.allowed}개 허용`;
        }
      });
    }
  });
}

function displayAdList() {
  if (!chrome.runtime.id) return;
  chrome.tabs.query({ active: true, currentWindow: true }, (tabs) => {
    if (tabs[0]) {
      chrome.tabs.sendMessage(tabs[0].id, { action: "getAdList" }, (response) => {
        const adList = document.getElementById('adList');
        if (!adList) return;
        if (chrome.runtime.lastError || !response || !response.ads) {
          adList.innerHTML = "<p>광고를 인식할 수 없습니다.</p>";
          return;
        }

        adList.innerHTML = response.ads
          .map((ad, index) => `
            <div class="ad-item">
              <span>${ad.content.substring(0, 20)}${ad.content.length > 20 ? '...' : ''}</span>
              <button class="block-btn" data-content="${ad.content}">차단</button>
            </div>
          `)
          .join('');

        document.querySelectorAll('.block-btn').forEach(button => {
          button.addEventListener('click', () => {
            const content = button.getAttribute('data-content');
            const keyword = prompt("이 광고를 차단할 키워드를 입력하세요:", content.split(' ')[0]);
            if (keyword) {
              saveKeyword(keyword);
            }
          });
        });
      });
    }
  });
}

// 초기화
try {
  initializePopup();
} catch (e) {
  console.error("Popup initialization failed:", e);
  document.body.innerHTML = "<p>오류 발생. 확장 프로그램을 새로고침하세요.</p>";
}