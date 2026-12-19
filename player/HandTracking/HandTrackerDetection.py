import cv2
import mediapipe as mp
import math

class HandDetector:
    # Initializes the hand detector with MediaPipe Hands and drawing utilities
    def __init__(self, mode=False, maxHands=2, modelComp=1, detectionCon=0.5, trackCon=0.5):
        self.mode = mode
        self.maxHands = maxHands
        self.detectionCon = detectionCon
        self.trackCon = trackCon
        self.modelComp = modelComp
        self.results = None
        self._frame_width = 0
        self._frame_height = 0

        self.mpHands = mp.solutions.hands
        self.hands = self.mpHands.Hands(
            static_image_mode=self.mode,
            max_num_hands=self.maxHands,
            model_complexity=self.modelComp,
            min_detection_confidence=self.detectionCon,
            min_tracking_confidence=self.trackCon,
        )
        self.mpDraw = mp.solutions.drawing_utils

    # Finds hands in the image and optionally draws landmarks
    def findHands(self, img, draw=True):
        self._frame_height, self._frame_width = img.shape[:2]
        self.results = self.hands.process(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))

        hand_landmarks = self.results.multi_hand_landmarks
        if hand_landmarks:
            for handLandmark in hand_landmarks:
                if draw:
                    self.mpDraw.draw_landmarks(img, handLandmark, self.mpHands.HAND_CONNECTIONS)
        return img

    # Finds the position of a specific hand's landmarks and optionally draws them
    def findPosition(self, img, handNo=0, draw=True):
        lmList = []
        hand_landmarks = self.results.multi_hand_landmarks if self.results else None
        if hand_landmarks and 0 <= handNo < len(hand_landmarks):
            height = self._frame_height or img.shape[0]
            width = self._frame_width or img.shape[1]
            for landmark_id, landmark in enumerate(hand_landmarks[handNo].landmark):
                cx, cy = int(landmark.x * width), int(landmark.y * height)
                lmList.append([landmark_id, cx, cy])
                if draw:
                    cv2.circle(img, (cx, cy), 5, (255, 0, 255), cv2.FILLED)
        return lmList

    # Closes the hand detector and releases resources
    def close(self):
        if hasattr(self, "hands") and self.hands:
            self.hands.close()

    # Detects finger gestures based on hand landmarks
    def detect_fingers(self, frame):
        if not self.results or not self.results.multi_hand_landmarks:
            return None
        lm = self.results.multi_hand_landmarks[0].landmark

        # Helper functions for calculating finger angles and determining if fingers are curled
        def finger_angle(tip_id, pip_id, mcp_id):
            tip = lm[tip_id]
            pip = lm[pip_id]
            mcp = lm[mcp_id]
            v1 = (tip.x - pip.x, tip.y - pip.y, tip.z - pip.z)
            v2 = (mcp.x - pip.x, mcp.y - pip.y, mcp.z - pip.z)
            dot = v1[0] * v2[0] + v1[1] * v2[1] + v1[2] * v2[2]
            magnitude = math.sqrt(
                (v1[0] * v1[0] + v1[1] * v1[1] + v1[2] * v1[2])
                * (v2[0] * v2[0] + v2[1] * v2[1] + v2[2] * v2[2])
            )
            cos_a = dot / (magnitude + 1e-6)
            cos_a = max(-1.0, min(1.0, cos_a))
            return math.degrees(math.acos(cos_a))

        # Determines if a finger is curled based on its distance from the palm and the middle joint
        def finger_curled(tip_id, mid_id, mcp_id):
            palm = lm[0]
            tip = lm[tip_id]
            mid = lm[mid_id]
            mcp = lm[mcp_id]
            tip_distance = (tip.x - palm.x) ** 2 + (tip.y - palm.y) ** 2 + (tip.z - palm.z) ** 2
            mid_distance = (mid.x - palm.x) ** 2 + (mid.y - palm.y) ** 2 + (mid.z - palm.z) ** 2
            mcp_distance = (mcp.x - palm.x) ** 2 + (mcp.y - palm.y) ** 2 + (mcp.z - palm.z) ** 2
            tip_closer = tip_distance < mcp_distance
            mid_closer = mid_distance < mcp_distance * 1.44
            return tip_closer and mid_closer

        THRESHOLD = 165
        # Determines if each finger is up based on the calculated angles
        index_up  = finger_angle(8,  7, 5)  > THRESHOLD
        middle_up = finger_angle(12, 11, 9) > THRESHOLD
        ring_up   = finger_angle(16, 15, 13) > THRESHOLD
        pinky_up  = finger_angle(20, 19, 17) > THRESHOLD

        is_fist = all(finger_curled(tip, mid, mcp) for tip, mid, mcp in [
            (8,  7, 5),
            (12, 11, 9),
            (16, 15, 13),
            (20, 19, 17),
        ])

        # Determines if the hand is making a pointer gesture
        is_pointer = (index_up and not middle_up and not ring_up and not pinky_up)

        # Fist gesture detection
        if is_fist:
            cv2.putText(frame, "fist", (10, 40), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0,0,255), 2, cv2.LINE_AA)
            return "fist"

        # Pointer direction gesture detection
        if is_pointer:
            dx = lm[8].x - lm[5].x
            dy = lm[8].y - lm[5].y
            angle = math.degrees(math.atan2(-dy, dx))

            if -45 <= angle <= 45:
                cv2.putText(frame, "Pointing Right", (10, 40), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0,255,0), 2, cv2.LINE_AA)
                return "right"
            elif 45 < angle <= 75:
                cv2.putText(frame, "Pointing Top-Right", (10, 40), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0,220,100), 2, cv2.LINE_AA)
                return "top_right"
            elif 75 < angle <= 105:
                cv2.putText(frame, "Pointing Up", (10, 40), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0,255,180), 2, cv2.LINE_AA)
                return "up"
            elif 105 < angle <= 140:
                cv2.putText(frame, "Pointing Top-Left", (10, 40), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0,180,220), 2, cv2.LINE_AA)
                return "top_left"
            else:
                cv2.putText(frame, "Pointing Left", (10, 40), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0,140,255), 2, cv2.LINE_AA)
                return "left"

        return None