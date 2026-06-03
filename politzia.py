import robomaster
from robomaster import robot
import time
import cv2
import numpy as np
import threading

# Parámetros visuales
FRAME_WIDTH = 480
FRAME_HEIGHT = 360
FACE_HEIGHT_THRESHOLD = 80
FACE_X_TOLERANCE = 50

# Variables compartidas
modo_observacion = False
detener_movimiento = threading.Event()
intruso_detectado = threading.Event()
nivel_bateria = 0

# Clasificador de rostros
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

# Hilo de visión
def vision_loop(camera, flight, drone):
    global modo_observacion, nivel_bateria

    last_battery_check = time.time()

    while not detener_movimiento.is_set():
        frame = camera.read_cv2_image(strategy="newest", timeout=5)
        if frame is None:
            continue

        frame = cv2.resize(frame, (FRAME_WIDTH, FRAME_HEIGHT))
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5)

        # Batería
        if time.time() - last_battery_check >= 1:
            try:
                nivel_bateria = drone.battery.get_battery()
                print(f"[INFO] Nivel de batería: {nivel_bateria}%")
            except Exception as e:
                print("[WARN] No se pudo obtener el nivel de batería:", e)
            last_battery_check = time.time()

        if len(faces) > 0:
            (x, y, w, h) = max(faces, key=lambda rect: rect[2] * rect[3])
            face_center_x = x + w // 2

            # Mostrar rostro
            cv2.rectangle(frame, (x, y), (x + w, y + h), (255, 0, 0), 2)

            if h >= FACE_HEIGHT_THRESHOLD:
                if not modo_observacion:
                    print("[ALERTA] Intruso detectado cerca. En modo observación.")
                modo_observacion = True
                intruso_detectado.set()

                # Seguimiento lateral
                frame_center_x = FRAME_WIDTH // 2
                offset_x = face_center_x - frame_center_x

                if abs(offset_x) > FACE_X_TOLERANCE:
                    if offset_x < 0:
                        print("[INFO] Girando hacia la izquierda (intruso a la izquierda).")
                        flight.rotate(-10)
                    else:
                        print("[INFO] Girando hacia la derecha (intruso a la derecha).")
                        flight.rotate(10)

                cv2.putText(frame, "Observando intruso (~1m)", (10, 30),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)

            else:
                if modo_observacion:
                    print("[INFO] Intruso se alejó. Reanudando patrullaje.")
                modo_observacion = False
                intruso_detectado.clear()
                cv2.putText(frame, "Persona lejos", (10, 30),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)

        else:
            if modo_observacion:
                print("[INFO] Intruso fuera de vista. Reanudando patrullaje.")
            modo_observacion = False
            intruso_detectado.clear()
            cv2.putText(frame, "Sin intruso", (10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

        # Mostrar batería
        cv2.putText(frame, f"Bateria: {nivel_bateria}%", (10, FRAME_HEIGHT - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

        # Mostrar frame
        cv2.imshow("Camara del Drone - Modo Observación", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            detener_movimiento.set()
            break

# Patrullaje cuadrado
def main():
    global modo_observacion

    tl_drone = robot.Drone()
    tl_drone.initialize()
    camera = tl_drone.camera
    flight = tl_drone.flight

    camera.start_video_stream(display=False)

    print("[INFO] Despegando...")
    flight.takeoff().wait_for_completed()
    flight.up(distance=85).wait_for_completed()  # 85 cm de altura aprox.

    print("[INFO] Altura ajustada.")

    # Iniciar hilo de visión
    vision_thread = threading.Thread(target=vision_loop, args=(camera, flight, tl_drone))
    vision_thread.start()

    try:
        for i in range(4):
            print(f"[INFO] Lado {i+1}/4. Observando en la esquina...")

            # Esperar mientras hay intruso
            while intruso_detectado.is_set():
                print("[INFO] Pausado: observando intruso antes de avanzar.")
                time.sleep(0.5)

            print("[INFO] Esperando 2 segundos sin intruso...")
            time.sleep(2)

            print("[INFO] Avanzando 1 metro...")
            flight.forward(distance=100).wait_for_completed()

            print("[INFO] Girando 90 grados...")
            flight.rotate(angle=90).wait_for_completed()

    except KeyboardInterrupt:
        print("[INFO] Interrupción manual.")

    finally:
        detener_movimiento.set()
        vision_thread.join()
        flight.land().wait_for_completed()
        camera.stop_video_stream()
        tl_drone.close()
        cv2.destroyAllWindows()
        print("[INFO] Drone aterrizado y sistema finalizado.")

if __name__ == '__main__':
    main()