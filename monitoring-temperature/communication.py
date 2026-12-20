# Подключение USB и Wi-Fi, прием данных
#import serial

#ser = serial.Serial(
    #port='COM3',  # номер порта
    #baudrate=115200,  # скорость обмена
    #timeout=1  # ожидание данных не более одной секунды за операцию чтения
#)

import random
import time


class Communication:

    def __init__(self):
        self.connected = False
        self.measuring = False
        self.temperature = 24.0
        self.start_time = None

    def connect(self):
        self.connected = True
        return True

    def disconnect(self):
        self.connected = False
        self.measuring = False

    def send_command(self, command):
        if command == "START":
            self.measuring = True
            self.start_time = time.time()

        elif command == "STOP":
            self.measuring = False

    def read_temperature(self):
        if not self.measuring:
            return None

        # Имитация небольшого изменения температуры
        self.temperature += random.uniform(-0.1, 0.1)

        elapsed_time = int((time.time() - self.start_time) * 1000)

        return {
            "time_ms": elapsed_time,
            "temp_c": round(self.temperature, 2)
        }