import robomaster
from robomaster import robot
import time
import cv2
import numpy as np

# HSV range for green
LOWER_GREEN = np.array([50, 100, 100])
UPPER_GREEN = np.array([70, 255, 255])

# HSV range for purple
LOWER_PURPLE = np.array([125, 100, 100])
UPPER_PURPLE = np.array([155, 255, 255])

# Frame center (480x360)
FRAME_WIDTH = 480
FRAME_HEIGHT = 360
CENTER_X = FRAME_WIDTH // 2
CENTER_Y = FRAME_HEIGHT // 2

# Threshold margin to avoid small movements
THRESH_X = 30
THRESH_Y = 30

def main():
    # Initialize drone
    tl_drone = robot.Drone()
    tl_drone.initialize()
    
    tl_camera = tl_drone.camera
    tl_camera.start_video_stream(display=False)

    print("[INFO] Video stream started. Show green to track, purple to stop.")

    try:
        while True:
            frame = tl_camera.read_cv2_image(strategy="newest", timeout=5)
            frame = cv2.resize(frame, (FRAME_WIDTH, FRAME_HEIGHT))
            hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

            # Green mask
            mask_green = cv2.inRange(hsv, LOWER_GREEN, UPPER_GREEN)
            contours_green, _ = cv2.findContours(mask_green, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)

            # Purple mask
            mask_purple = cv2.inRange(hsv, LOWER_PURPLE, UPPER_PURPLE)
            contours_purple, _ = cv2.findContours(mask_purple, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)

            if contours_purple:
                print("[INFO] Purple detected - ending process and simulating landing.")
                break

            elif contours_green:
                # Track largest green object
                largest = max(contours_green, key=cv2.contourArea)
                x, y, w, h = cv2.boundingRect(largest)
                cx = x + w // 2
                cy = y + h // 2

                # Determine position error
                error_x = cx - CENTER_X
                error_y = CENTER_Y - cy  # Inverted for vertical

                # Simulated tracking response
                move_x = "centered" if abs(error_x) < THRESH_X else ("left" if error_x < 0 else "right")
                move_y = "centered" if abs(error_y) < THRESH_Y else ("up" if error_y > 0 else "down")

                print(f"[TRACKING] Green detected at ({cx}, {cy}) → Move: {move_y}, Turn: {move_x}")

                # Optional: draw on screen
                cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
                cv2.circle(frame, (cx, cy), 5, (255, 0, 0), -1)
                cv2.putText(frame, "Tracking green", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

            else:
                print("[INFO] No green or purple detected.")

            # Show frame
            cv2.imshow("Drone Camera", frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

    except KeyboardInterrupt:
        print("[INFO] Manual interruption - exiting.")

    finally:
        tl_camera.stop_video_stream()
        tl_drone.close()
        cv2.destroyAllWindows()
        print("[INFO] Camera stopped and drone disconnected.")

if __name__ == '__main__':
    main()
