import torch
import cv2
from torch.autograd import Variable
import time

# model = torch.hub.load('ultralytics/yolov5', 'custom', 'yolov5nV2.pt', force_reload=True)
model = torch.hub.load('.', 'custom',  'yolov5nV4.onnx', source='local', force_reload=True)
model.iou = 0.5

input_file = 'yaloo.mp4'
output_file = 'yaloo_yolov5nV4_onnx.mp4'

cap = cv2.VideoCapture(input_file)
fourcc = cv2.VideoWriter_fourcc(*'XVID')
resolution = (int(cap.get(3)), int(cap.get(4)))
out = cv2.VideoWriter(output_file, fourcc, 24.0, resolution)

while cap.isOpened():
    start = time.time()
    ret, frame = cap.read()
    if not ret:
        break

    # 프레임을 화면에 표시합니다.
    # cv2.imshow('Webcam', frame)
    # frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = model(cv2.resize(frame, (640, 640)))

    for volume in results.xyxy[0]:
        xyxy = volume.numpy()
        # print((xyxy[0], xyxy[1]), (xyxy[2], xyxy[3]))
        xyxy[0] = xyxy[0] / 640 * resolution[0]
        xyxy[2] = xyxy[2] / 640 * resolution[0]
        xyxy[1] = xyxy[1] / 640 * resolution[1]
        xyxy[3] = xyxy[3] / 640 * resolution[1]
        cv2.rectangle(frame, (int(xyxy[0]), int(xyxy[1])), (int(xyxy[2]), int(xyxy[3])), color=(0, 255, 0), thickness=2)
        cv2.putText(frame, f'{xyxy[4]:.3f}', (int(xyxy[0]), int(xyxy[1])), fontFace=cv2.FONT_HERSHEY_SIMPLEX, fontScale=1, color=(0, 255, 0), thickness=2)

    dt = (time.time() - start) * 1000
    cv2.putText(frame, f'Inference : {dt:.1f}ms', (0, 100), fontFace=cv2.FONT_HERSHEY_SIMPLEX, fontScale=1,
                color=(0, 0, 255), thickness=2)
    # 결과를 출력 동영상 파일에 저장합니다.
    out.write(frame)
    cv2.imshow('Frame', frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break
    print(f'{dt}')

cap.release()
out.release()
cv2.destroyAllWindows()