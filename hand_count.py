import cv2
import mediapipe as mp
import math

# Initialize MediaPipe Hands
mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils

# Use MediaPipe 0.10.21 compatible settings
hands = mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.8,  # Increased for better accuracy
    min_tracking_confidence=0.5
)

# Landmark IDs for finger tips
tip_ids = [8, 12, 16, 20]

# Use CAP_DSHOW for Windows camera stability
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

while cap.isOpened():
    success, img = cap.read()
    if not success:
        break

    img = cv2.flip(img, 1)
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    results = hands.process(img_rgb)

    lm_list = []
    if results.multi_hand_landmarks:
        for hand_lms in results.multi_hand_landmarks:
            mp_draw.draw_landmarks(img, hand_lms, mp_hands.HAND_CONNECTIONS)
            for id, lm in enumerate(hand_lms.landmark):
                h, w, c = img.shape
                cx, cy = int(lm.x * w), int(lm.y * h)
                lm_list.append([id, cx, cy])

    if len(lm_list) != 0:
        fingers = []

        # --- ADVANCED THUMB LOGIC ---
        # Calculate Euclidean distance: Tip(4) to PinkyBase(17) vs Joint(3) to PinkyBase(17)
        d_tip = math.sqrt((lm_list[4][1] - lm_list[17][1])
                          ** 2 + (lm_list[4][2] - lm_list[17][2])**2)
        d_joint = math.sqrt(
            (lm_list[3][1] - lm_list[17][1])**2 + (lm_list[3][2] - lm_list[17][2])**2)

        if d_tip > d_joint:
            fingers.append(1)
        else:
            fingers.append(0)

        # --- 4 FINGERS LOGIC ---
        for id in tip_ids:
            # If Tip is higher (lower Y) than the PIP joint (2 nodes down)
            if lm_list[id][2] < lm_list[id - 2][2]:
                fingers.append(1)
            else:
                fingers.append(0)

        total_fingers = fingers.count(1)

        # UI Display
        cv2.rectangle(img, (20, 20), (170, 150), (0, 255, 0), cv2.FILLED)
        cv2.putText(img, str(total_fingers), (45, 125),
                    cv2.FONT_HERSHEY_PLAIN, 10, (255, 0, 0), 10)

    cv2.imshow("Hand Tracker Pro", img)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
