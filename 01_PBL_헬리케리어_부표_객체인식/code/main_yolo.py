import os
import sys
import cv2
import torch

# ============================================================
# 0. 실행 위치 고정 (경로 오류 방지)
# ============================================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
os.chdir(BASE_DIR)

# ============================================================
# 1. YOLOv5 로컬 경로 추가 (중복 import 방지)
# ============================================================
YOLO_PATH = os.path.join(BASE_DIR, "yolov5")
if YOLO_PATH not in sys.path:
    sys.path.insert(0, YOLO_PATH)

from models.common import DetectMultiBackend
from utils.torch_utils import select_device
from utils.general import non_max_suppression, scale_boxes
from utils.augmentations import letterbox

# ============================================================
# 2. 파일 경로 설정
# ============================================================
WEIGHTS = os.path.join(BASE_DIR, "best.pt")
INPUT_VIDEO = os.path.join(BASE_DIR, "1-4.mp4")
OUTPUT_VIDEO = os.path.join(BASE_DIR, "1-4_output.mp4")

# ============================================================
# 3. 모델 로드
# ============================================================
device = select_device("cpu")
model = DetectMultiBackend(WEIGHTS, device=device)
stride, names, pt = model.stride, model.names, model.pt

# ============================================================
# 4. 비디오 열기
# ============================================================
cap = cv2.VideoCapture(INPUT_VIDEO)
if not cap.isOpened():
    print("❌ 입력 영상 열기 실패:", INPUT_VIDEO)
    exit()

fourcc = cv2.VideoWriter_fourcc(*"mp4v")
fps = cap.get(cv2.CAP_PROP_FPS)
width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
out = cv2.VideoWriter(OUTPUT_VIDEO, fourcc, fps, (width, height))

print("🔍 객체 탐지 시작...")

# ============================================================
# 5. 프레임 반복 처리
# ============================================================
while True:
    ret, frame = cap.read()
    if not ret:
        break

    # ----------------------
    # YOLOv5 입력 전처리
    # ----------------------
    img = letterbox(frame, 640, stride=stride)[0]
    img = img[:, :, ::-1].transpose(2, 0, 1).copy()   # ★ stride 에러 해결(copy)
    img = torch.from_numpy(img).float() / 255.0
    img = img.unsqueeze(0)

    # ----------------------
    # 추론
    # ----------------------
    pred = model(img)
    pred = non_max_suppression(pred, 0.25, 0.45)

    # ----------------------
    # 결과 처리
    # ----------------------
    for det in pred:
        if len(det):
            det[:, :4] = scale_boxes(img.shape[2:], det[:, :4], frame.shape).round()
            for *xyxy, conf, cls in det:
                x1, y1, x2, y2 = map(int, xyxy)
                label = f"{names[int(cls)]} {conf:.2f}"

                cv2.rectangle(frame, (x1, y1), (x2, y2), (0,255,0), 2)
                cv2.putText(frame, label, (x1, y1 - 10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0,255,0), 2)

    # ----------------------
    # 출력
    # ----------------------
    out.write(frame)
    cv2.imshow("YOLO Detection", frame)

    if cv2.waitKey(1) == ord('q'):
        break

# ============================================================
# 6. 자원 해제
# ============================================================
cap.release()
out.release()
cv2.destroyAllWindows()

print("🎉 완료:", OUTPUT_VIDEO)
