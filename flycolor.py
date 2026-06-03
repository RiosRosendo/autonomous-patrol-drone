import robomaster
from robomaster import robot
import time
import cv2
import numpy as np

# HSV range for green detection
LOWER_GREEN = np.array([50, 100, 100])
UPPER_GREEN = np.array([70, 255, 255])

# Frame parameters
FRAME_WIDTH = 480
FRAME_HEIGHT = 360
CENTER_X = FRAME_WIDTH // 2
CENTER_Y = FRAME_HEIGHT // 2

# PD control gains
Kp_yaw = 0.4
Kd_yaw = 0.2
Kp_z = 0.3
Kd_z = 0.1

def main():
    # --- Initialize drone and camera ---
    tl_drone = robot.Drone()
    tl_drone.initialize()
    tl_camera = tl_drone.camera
    tl_flight = tl_drone.flight

    # Start video stream (display=False for raw access)
    tl_camera.start_video_stream(display=False)
    print("[INFO] Camera stream started.")

    # --- Take off and hover ---
    print("[INFO] Taking off...")
    tl_flight.takeoff().wait_for_completed()
    time.sleep(2)
    print("[INFO] Hovering. Tracking green. Press 'q' to land.")

    # Initialize previous-error terms for PD
    prev_error_yaw = 0
    prev_error_z = 0

    try:
        while True:
            # 1) Grab frame
            frame = tl_camera.read_cv2_image(strategy="newest", timeout=5)
            frame = cv2.resize(frame, (FRAME_WIDTH, FRAME_HEIGHT))
            hsv   = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

            # 2) Mask for green
            mask  = cv2.inRange(hsv, LOWER_GREEN, UPPER_GREEN)
            cnts, _ = cv2.findContours(mask, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)

            if cnts:
                # --- Compute control ---
                largest = max(cnts, key=cv2.contourArea)
                x, y, w, h = cv2.boundingRect(largest)
                cx = x + w//2
                cy = y + h//2

                # Yaw control (left/right)
                error_yaw = cx - CENTER_X
                d_yaw     = error_yaw - prev_error_yaw
                yaw_speed = int(Kp_yaw*error_yaw + Kd_yaw*d_yaw)
                yaw_speed = int(np.clip(yaw_speed, -90, 90))

                # Altitude control (up/down)
                error_z = CENTER_Y - cy
                d_z     = error_z - prev_error_z
                ud      = int(Kp_z*error_z + Kd_z*d_z)
                ud      = int(np.clip(ud, -20, 20))

                tl_flight.rc(0, 0, ud, yaw_speed)

                # Draw feedback on frame
                cv2.rectangle(frame, (x, y), (x+w, y+h), (0,255,0), 2)
                cv2.circle(frame, (cx, cy), 5, (255,0,0), -1)
                cv2.putText(frame, "Tracking green", (10,30),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0,255,0), 2)

                prev_error_yaw = error_yaw
                prev_error_z   = error_z

            else:
                # No green → hover in place
                tl_flight.rc(0, 0, 0, 0)

            # 3) Show what the drone sees
            cv2.imshow("Tello Drone Camera", frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                print("[INFO] 'q' pressed → landing.")
                break

    except KeyboardInterrupt:
        print("[INFO] Interrupted → landing.")

    finally:
        # Land and clean up
        tl_flight.land().wait_for_completed()
        tl_camera.stop_video_stream()
        tl_drone.close()
        cv2.destroyAllWindows()
        print("[INFO] Drone landed and resources released.")

if __name__ == '__main__':
    main()
