import robomaster
import time 
from robomaster import robot
import cv2 as cv2

if __name__ == '__main__':
    # Inicializacion de dron
    tl_drone = robot.Drone()
    tl_drone.initialize()

    # Control de vuelo
    tl_flight = tl_drone.flight

    # Checar nivel de bateria
    tl_battery = tl_drone.battery
    battery_info = tl_battery.get_battery()
    print("Drone battery soc: {0}".format(battery_info))

    # Set the QUAV to takeoff
    tl_flight.takeoff().wait_for_completed()

    tl_camera = tl_drone.camera
    tl_camera.start_video_stream(display=False)
    tl_camera.set_fps("high")
    tl_camera.set_resolution("high")
    tl_camera.set_bitrate(6)

    # Addd a delay to ramain in hover
    print("Inicianddo trayectoria circular")
    tl_flight.rc(a=0,b=30,c=0,d=40)

    # Visualizar 300 frames (~10 seg)
    for i in range(300):
        img = tl_camera.read_cv2_image()
        if img is not None:
            cv2.imshow("Drone", img)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        time.sleep(1/30)  # ~30 fps
    
    # Stop movement 
    tl_flight.rc(a=0,b=0,c=0,d=0)
    time.sleep(1)   

    print("Finalizado")
    # Set the QUAV to land
    tl_flight.land().wait_for_completed()
    # 
    tl_camera.stop_video_stream()
    cv2.destroyAllWindows()
    # Close resources
    tl_drone.close()