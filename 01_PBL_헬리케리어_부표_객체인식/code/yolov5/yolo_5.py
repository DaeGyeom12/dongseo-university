import torch
import cv2
import time
from pathlib import Path

# --- 설정 (Configuration) ---
# YOLOv5 레포지토리 폴더와 가중치 파일 경로를 지정합니다.
# 다운로드하신 폴더 이름이 'yolov5-master'라고 가정하고 경로를 수정했습니다.
YOLO_REPO_PATH = 'yolov5-master'
WEIGHTS_PATH = 'best.pt'

# 입력 및 출력 파일 경로
INPUT_FILE = 'testVideo_1.mp4'
OUTPUT_FILE = 'testVideo_1_yolov5_detected.mp4'  # MP4 코덱에 맞게 확장자 유지

# 탐지 신뢰도(Confidence) 설정
CONFIDENCE_THRESHOLD = 0.25

# --- 모델 로드 (YOLOv5는 내부적으로 PyTorch Hub를 사용) ---
try:
    # 로컬 YOLOv5 저장소를 기반으로 커스텀 모델 로드
    # YOLOv5는 프레임을 입력받을 때 내부적으로 640x640으로 리사이징을 처리합니다.
    model = torch.hub.load(
        YOLO_REPO_PATH,
        'custom',
        path=WEIGHTS_PATH,
        source='local'
    )
    # 신뢰도(Confidence) 임계값 설정
    model.conf = CONFIDENCE_THRESHOLD
    print(f"YOLOv5 모델 로드 성공: {WEIGHTS_PATH}")
except Exception as e:
    print(f"모델 로드 실패! '{YOLO_REPO_PATH}' 폴더와 '{WEIGHTS_PATH}' 파일 경로를 확인해주세요.")
    print(f"오류: {e}")
    exit()

# --- 동영상 입출력 설정 ---
cap = cv2.VideoCapture(INPUT_FILE)
if not cap.isOpened():
    print(f"입력 파일 '{INPUT_FILE}'을(를) 열 수 없습니다. 경로를 확인해주세요.")
    exit()

# 동영상 정보 가져오기
frame_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
frame_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
fps = cap.get(cv2.CAP_PROP_FPS)
resolution = (frame_width, frame_height)

# VideoWriter 설정: H.264 코덱을 위해 'mp4v' 코덱 사용 (MP4 파일에 적합)
# 시스템 환경에 따라 'XVID' 코덱을 사용하고 출력 파일명을 '.avi'로 변경할 수도 있습니다.
fourcc = cv2.VideoWriter_fourcc(*'mp4v')
out = cv2.VideoWriter(OUTPUT_FILE, fourcc, fps, resolution)

# --- 프레임 처리 루프 ---
print("객체 탐지를 시작합니다...")
frame_count = 0
total_inference_time = 0

while cap.isOpened():
    start_time = time.time()
    ret, frame = cap.read()

    if not ret:
        break

    frame_count += 1

    # 1. 모델 추론 (원본 프레임을 그대로 전달, YOLOv5가 내부적으로 처리)
    # resize(640, 640) 과정을 없애고, 원본 프레임을 직접 전달합니다.
    results = model(frame)

    # 2. 결과 시각화 (YOLOv5의 내장 render 기능 사용)
    # model(frame)의 결과 객체는 경계 상자, 레이블을 원본 크기에 맞춰 자동으로 그려줍니다.
    # [0] 인덱스는 단일 프레임 결과를 의미합니다.
    rendered_frame = results.render()[0]

    # 추론 시간 계산 및 프레임에 표시
    inference_time_ms = (time.time() - start_time) * 1000
    total_inference_time += inference_time_ms

    # 시간 정보 표시 (원본 프레임에 덮어쓰기)
    cv2.putText(rendered_frame,
                f'Inference: {inference_time_ms:.1f}ms',
                (10, 50),
                fontFace=cv2.FONT_HERSHEY_SIMPLEX,
                fontScale=1,
                color=(0, 0, 255),
                thickness=2)

    # 결과를 출력 동영상 파일에 저장
    out.write(rendered_frame)

    # 실시간 미리보기 (선택 사항)
    cv2.imshow('YOLOv5 Detection', rendered_frame)

    # 'q' 키를 누르면 종료
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# --- 자원 해제 및 종료 메시지 ---
cap.release()
out.release()
cv2.destroyAllWindows()

if frame_count > 0:
    avg_inference_time = total_inference_time / frame_count
    print(f"\n--- 처리 완료 ---")
    print(f"총 프레임 수: {frame_count}개")
    print(f"평균 추론 시간: {avg_inference_time:.1f}ms per frame")
    print(f"탐지 결과 동영상: {OUTPUT_FILE}로 저장되었습니다.")
else:
    print("처리된 프레임이 없습니다.")