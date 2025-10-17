import cv2
import mediapipe as mp
import time
import pygame
from gtts import gTTS
import os

mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils
hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7)
pygame.mixer.init()

voice_cache = {}

def play_audio(text):
    try:
        if text not in voice_cache:
            filename = f"voice_{text.replace(' ', '_')}.mp3"
            tts = gTTS(text=text, lang='id')
            tts.save(filename)
            voice_cache[text] = filename

        if not pygame.mixer.music.get_busy():
            pygame.mixer.music.load(voice_cache[text])
            pygame.mixer.music.play()
    except Exception as e:
        print(f"⚠️ Error audio: {e}")

def fingers_up(hand_landmarks):
    tips = [4, 8, 12, 16, 20]
    fingers = []

    if hand_landmarks.landmark[tips[0]].x < hand_landmarks.landmark[tips[0] - 1].x:
        fingers.append(1)
    else:
        fingers.append(0)

    for id in range(1, 5):
        if hand_landmarks.landmark[tips[id]].y < hand_landmarks.landmark[tips[id] - 2].y:
            fingers.append(1)
        else:
            fingers.append(0)
    return fingers

cap = cv2.VideoCapture(0)
print("✅ Sistem siap! Tekan 'Q' untuk keluar.")

last_gesture = None
last_time = 0
cooldown = 2  

while cap.isOpened():
    success, frame = cap.read()
    if not success:
        print("⚠️ Gagal membaca kamera...")
        continue

    frame = cv2.flip(frame, 1)
    results = hands.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))

    gesture_text = None

    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
            finger_states = fingers_up(hand_landmarks)

            if finger_states == [1, 1, 1, 1, 1]:
                gesture_text = "Perkenalkan"
            elif finger_states == [0, 1, 0, 0, 0]:
                gesture_text = "Nama Saya"
            elif finger_states == [0, 1, 0, 0, 1]:
                gesture_text = "Kafka"
                
            elif finger_states == [0, 0, 0, 0, 0]:
                gesture_text = "Terima Kasih"

            current_time = time.time()
            if gesture_text and (gesture_text != last_gesture or current_time - last_time > cooldown):
                print(f"🖐 Gesture terdeteksi: {gesture_text}")
                play_audio(gesture_text)
                last_gesture = gesture_text
                last_time = current_time


            if gesture_text:
                cv2.putText(frame, gesture_text, (50, 100),
                            cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 3)

    cv2.imshow("Hand Gesture Realtime", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        print("👋 Program dihentikan.")
        break

cap.release()
cv2.destroyAllWindows()

for f in voice_cache.values():
    if os.path.exists(f):
        os.remove(f)
