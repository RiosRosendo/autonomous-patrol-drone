import robomaster
import time 
from robomaster import robot


if __name__ == '__main__':
    tl_drone = robot.Drone()
    tl_drone.initialize()

    tl_flight = tl_drone.flight

    #Get battery status
    tl_battery =tl_drone.battery
    battery_info = tl_battery.get_battery()
    print("Drone battery soc: {0}".format(battery_info))

    # Set the QUAV to takeoff
    tl_flight.takeoff().wait_for_completed()

    # Add a delay to remain in hover
    print("Remaning in hover")
    time.sleep(2)

    side=50
    print("Square is about to start")
    tl_flight.forward(distance=side).wait_for_completed()
    time.sleep(1)
    tl_flight.right(distance=side).wait_for_completed()
    time.sleep(1)
    tl_flight.backward(distance=side).wait_for_completed()
    time.sleep(1)
    tl_flight.left(distance=side).wait_for_completed()
    time.sleep(1)

    # Set the QUAV to land
    tl_flight.land().wait_for_completed()
   

    # Close resources
    tl_drone.close()

