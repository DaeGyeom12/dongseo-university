import cv2
import numpy as np
import os  # 파일 경로 확인을 위해 os 모듈 추가


def detect_yellow_in_video(video_path):
    # 1. 비디오 캡처 객체 생성 (파일 경로 사용)
    cap = cv2.VideoCapture(video_path)

    # 파일 존재 및 성공적인 열림 확인
    if not os.path.exists(video_path):
        print(f"Error: Video file not found at path: {video_path}")
        return

    if not cap.isOpened():
        print(f"Error: Could not open video file: {video_path}")
        return

    # 노란색의 HSV 임계값 정의 (주변 조명 및 톤에 따라 조정 가능)
    # H: 20-40, S: 100-255, V: 100-255
    lower_yellow = np.array([20, 100, 100])
    upper_yellow = np.array([40, 255, 255])

    # 비디오 처리 루프
    while cap.isOpened():
        # 2. 프레임 읽기
        ret, frame = cap.read()

        # 프레임을 읽지 못하거나(영상 끝) 에러가 발생하면 루프 종료
        if not ret:
            print("Video stream ended or error occurred.")
            break

        # 3. BGR에서 HSV 색 공간으로 변환
        hsv_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

        # 4. HSV 임계값을 사용하여 노란색 마스크 생성
        # 노란색 영역은 흰색(255), 나머지는 검은색(0)
        mask = cv2.inRange(hsv_frame, lower_yellow, upper_yellow)

        # 5. 비트 AND 연산을 통해 노란색 영역만 추출
        yellow_only = cv2.bitwise_and(frame, frame, mask=mask)

        # 6. 결과 화면에 표시
        cv2.imshow('Original Video', frame)
        cv2.imshow('Yellow Detection Result', yellow_only)

        # 10ms 동안 키 입력을 기다림. 'q' 키를 누르면 종료.
        # 비디오 재생 속도에 따라 waitKey의 숫자를 조정하여 재생 속도를 조절할 수 있습니다.
        if cv2.waitKey(10) & 0xFF == ord('q'):
            break

    # 7. 정리 작업
    cap.release()  # 비디오 캡처 객체 해제
    cv2.destroyAllWindows()  # 모든 창 닫기


# --- 실행 부분 ---
# TODO: 여기에 실제 영상 파일 경로를 입력하세요!
# 예: video_file_path = 'C:/Users/user/Videos/my_test_video.mp4'
# 예: video_file_path = './test_video.avi' (현재 스크립트 파일과 같은 폴더에 있을 경우)
video_file_path = 'testVideo_1.mp4'

detect_yellow_in_video(video_file_path)