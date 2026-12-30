import torch
import cv2
import numpy as np
from pathlib import Path
import time
# YOLOv5 모델 로드 (로컬 경로에서)
model = torch.hub.load(Path('yolov5'), 'custom', path=Path('best.pt'), source='local')

# 웹캠 초기화
cap = cv2.VideoCapture(0)

firstTime = time.time()
dt = 0

while cap.isOpened():
    secondTime = time.time()
    dt = secondTime - firstTime
    print(dt)
    dt =0
    firstTime = secondTime

    ret, frame = cap.read()
    if not ret:
        print("웹캠에서 프레임을 읽을 수 없습니다.")
        break

    # YOLOv5 모델로 예측
    results = model(frame)

    # 결과를 이미지에 그리기
    annotated_frame = np.squeeze(results.render())

    # 이미지 표시
    cv2.imshow('YOLOv5 Detection', annotated_frame)

    # 'q' 키를 누르면 루프 종료
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# 리소스 해제
cap.release()
cv2.destroyAllWindows()
