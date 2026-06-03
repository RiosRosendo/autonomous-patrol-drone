import robomaster
import time
from robomaster import robot

if __name__ == '__main__':  # Corrección del if
    tl_drone = robot.Drone()
    tl_drone.initialize()

    tl_flight = tl_drone.flight

    # Obtener nivel de batería
    tl_battery = tl_drone.battery
    battery_info = tl_battery.get_battery()
    print("Nivel de batería del dron: {0}".format(battery_info))

    # Despegue
    tl_flight.takeoff().wait_for_completed()
    print("Permaneciendo en hover...")
    time.sleep(2)

    # Parámetros del triángulo
    lado = 50  # longitud de cada lado en centímetros
    angulo = 120  # ángulo de giro para triángulo equilátero

    # Volar en forma de triángulo
    print("Volando en patrón triangular")
    for i in range(3):
        tl_flight.forward(distance=lado).wait_for_completed()
        tl_flight.rotate(angle=angulo).wait_for_completed()
        time.sleep(1)

    # Esperar brevemente antes de aterrizar
    time.sleep(2)

    # Aterrizaje
    tl_flight.land().wait_for_completed()
    tl_drone.close()
