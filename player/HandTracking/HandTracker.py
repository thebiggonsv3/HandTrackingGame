import os
import subprocess
import sys
import cv2
import time
import json
import socket

# Ensure the project root is on sys.path so `player.HandTracking` imports work
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

PID_FILE = os.path.join(os.path.dirname(__file__), "handtracker.pid")
if os.path.exists(PID_FILE):
    try:
        with open(PID_FILE, "r", encoding="utf-8") as pidfile:
            old_pid = int(pidfile.read().strip())
        if old_pid != os.getpid():
            subprocess.run(["taskkill", "/PID", str(old_pid), "/F"], capture_output=True, text=True)
    except Exception:
        pass

with open(PID_FILE, "w", encoding="utf-8") as pidfile:
    pidfile.write(str(os.getpid()))

# module responsible for detecting hand landmarks and gestures
import player.HandTracking.HandTrackerDetection as htm

pTime = 0
cTime = 0
capture = cv2.VideoCapture(0)
if not capture.isOpened():
    print('HandTracker: ERROR opening camera device 0', flush=True)
detector = htm.HandDetector()

VERBOSE = True

# Simple TCP server to send gesture messages to clients (Godot connects on 127.0.0.1:5000)
server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server.bind(('127.0.0.1', 5000))
server.listen(1)
server.settimeout(0.001)
print('HandTracker: listening on 127.0.0.1:5000', flush=True)
client = None

# Attempts to connect to a client to send gesture messages
def send_gesture(action):
    global client
    try:
        if client is None:
            client, addr = server.accept()
            client.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
            client.settimeout(0.1)
            print(f'HandTracker: accepted connection from {addr}', flush=True)
    except socket.timeout:
        pass
    except Exception as ex:
        print(f'HandTracker: accept error: {ex}', flush=True)

    if client is None:
        return

    # Send the gesture message to the connected client
    try:
        data = (json.dumps({"type": "gesture", "action": action}, separators=(",", ":")) + "\n").encode("utf-8")
        client.sendall(data)
    except socket.timeout:
        pass
    except (socket.error, OSError):
        client.close()
        client = None

# Main loop for capturing video, detecting hand gestures, and sending them to the client
while True:
    success, img = capture.read()
    if not success:
        time.sleep(0.01)
        continue

    img = detector.findHands(img)
    action = None
    try:
        action = detector.detect_fingers(img)
        if VERBOSE and action:
            print(f'HandTracker: detect_fingers returned {action}', flush=True)
    except Exception as e:
        if VERBOSE:
            print(f'HandTracker: detect_fingers exception: {e}', flush=True)
        action = None

    # Map detector actions to Godot input names
    if action:
        if action == 'top_left':
            game_action = 'move_left_up'
        elif action == 'top_right':
            game_action = 'move_right_up'
        elif action == 'left':
            game_action = 'move_left'
        elif action == 'right':
            game_action = 'move_right'
        elif action == 'up':
            game_action = 'jump'
        elif action == 'left_up':
            game_action = 'move_left_up'
        elif action == 'right_up':
            game_action = 'move_right_up'
        elif action == 'fist':
            game_action = 'attack'
        else:
            game_action = None

        if game_action:
            send_gesture(game_action)


    # Update FPS display and show the video frame
    cTime = time.time()
    fps = 1 / (cTime - pTime) if (cTime - pTime) > 0 else 0
    pTime = cTime

    cv2.putText(img, str(int(fps)), (10, 70), cv2.FONT_HERSHEY_PLAIN, 3, (255, 0, 255), 3)

    cv2.imshow("Image", img)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Cleanup
server.close()
if client is not None:
    client.close()
capture.release()
cv2.destroyAllWindows()
detector.close()
try:
    os.remove(PID_FILE)
except Exception:
    pass