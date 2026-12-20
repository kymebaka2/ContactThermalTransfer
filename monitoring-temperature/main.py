
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import time
import os

from communication import Communication
from temperature_graph import TemperatureGraph
from data_logger import DataLogger


class TemperatureMonitor:

    def __init__(self, root):

        self.root = root
        self.root.title("PT100 Temperature Monitor")
        self.root.geometry("1200x1000")
        self.root.minsize(800, 600)

        # Основные модули
        self.communication = Communication()
        self.graph = None
        self.logger = DataLogger()

        # Состояние приложения
        self.measuring = False
        self.measurement_number = 0
        self.measurement_origin = None

        # Подключаем искусственный генератор
        self.communication.connect()

        self.create_interface()

        self.root.protocol(
            "WM_DELETE_WINDOW",
            self.close_application
        )

    # -----------------------------------------
    # СОЗДАНИЕ ИНТЕРФЕЙСА
    # -----------------------------------------

    def create_interface(self):

        main_frame = ttk.Frame(
            self.root,
            padding=10
        )
        main_frame.pack(
            fill=tk.BOTH,
            expand=True
        )

        # Заголовок
        title = ttk.Label(
            main_frame,
            text="PT100 Temperature Monitoring System",
            font=("Arial", 18, "bold")
        )
        title.pack(pady=10)

        # Состояние подключения
        connection_frame = ttk.LabelFrame(
            main_frame,
            text="Connection",
            padding=10
        )
        connection_frame.pack(
            fill=tk.X,
            pady=5
        )

        self.connection_label = ttk.Label(
            connection_frame,
            text="Simulation generator connected",
            foreground="green"
        )
        self.connection_label.pack(side=tk.LEFT)

        # Управление измерениями
        control_frame = ttk.LabelFrame(
            main_frame,
            text="Measurement control",
            padding=10
        )
        control_frame.pack(
            fill=tk.X,
            pady=5
        )

        self.start_button = ttk.Button(
            control_frame,
            text="START",
            command=self.start_measurement
        )
        self.start_button.pack(
            side=tk.LEFT,
            padx=10
        )

        self.stop_button = ttk.Button(
            control_frame,
            text="STOP",
            command=self.stop_measurement,
            state=tk.DISABLED
        )
        self.stop_button.pack(
            side=tk.LEFT,
            padx=10
        )

        self.measurement_status = ttk.Label(
            control_frame,
            text="Measurement stopped"
        )
        self.measurement_status.pack(
            side=tk.LEFT,
            padx=20
        )

        # Отображение текущей температуры
        temperature_frame = ttk.LabelFrame(
            main_frame,
            text="Current temperature",
            padding=10
        )
        temperature_frame.pack(
            fill=tk.X,
            pady=10
        )

        self.temperature_label = ttk.Label(
            temperature_frame,
            text="--.-- °C",
            font=("Arial", 36, "bold")
        )
        self.temperature_label.pack(pady=5)

        self.time_label = ttk.Label(
            temperature_frame,
            text="Waiting for measurements..."
        )
        self.time_label.pack()

        # Область графика
        graph_frame = ttk.LabelFrame(
            main_frame,
            text="Temperature graph",
            padding=5
        )
        graph_frame.pack(
            fill=tk.BOTH,
            expand=True,
            pady=5
        )

        self.graph = TemperatureGraph(graph_frame)

        # Кнопки сохранения и очистки
        buttons_frame = ttk.LabelFrame(
            main_frame,
            text="Data management",
            padding=10
        )
        buttons_frame.pack(
            fill=tk.X,
            pady=10
        )

        self.save_button = ttk.Button(
            buttons_frame,
            text="SAVE CSV",
            command=self.save_data
        )
        self.save_button.pack(
            side=tk.LEFT,
            padx=10
        )

        self.clear_button = ttk.Button(
            buttons_frame,
            text="CLEAR DATA",
            command=self.clear_data
        )
        self.clear_button.pack(
            side=tk.LEFT,
            padx=10
        )

        # Нижняя строка состояния
        self.status_bar = ttk.Label(
            main_frame,
            text="Application ready",
            relief=tk.SUNKEN,
            anchor=tk.W
        )
        self.status_bar.pack(
            fill=tk.X,
            pady=5
        )

    # -----------------------------------------
    # ЗАПУСК ИЗМЕРЕНИЙ
    # -----------------------------------------

    def start_measurement(self):

        if self.measuring:
            return

        self.communication.send_command("START")

        self.measuring = True

        # Начало общей временной шкалы
        if self.measurement_origin is None:
            self.measurement_origin = time.monotonic()

        self.start_button.config(
            state=tk.DISABLED
        )

        self.stop_button.config(
            state=tk.NORMAL
        )

        self.measurement_status.config(
            text="Measurement running"
        )

        self.status_bar.config(
            text="Measurement started"
        )

        # Запускаем первое измерение
        self.update_measurement()

    # -----------------------------------------
    # ОСТАНОВКА ИЗМЕРЕНИЙ
    # -----------------------------------------

    def stop_measurement(self):

        if not self.measuring:
            return

        self.communication.send_command("STOP")

        self.measuring = False

        self.start_button.config(
            state=tk.NORMAL
        )

        self.stop_button.config(
            state=tk.DISABLED
        )

        self.measurement_status.config(
            text="Measurement stopped"
        )

        self.status_bar.config(
            text="Measurement stopped"
        )

    # -----------------------------------------
    # ПОЛУЧЕНИЕ И ОБРАБОТКА ТЕМПЕРАТУРЫ
    # -----------------------------------------

    def update_measurement(self):

        if not self.measuring:
            return

        try:
            data = self.communication.read_temperature()

            if data is not None:

                temperature = data["temp_c"]

                time_ms = int(
                    (time.monotonic() - self.measurement_origin)
                    * 1000
                )

                time_seconds = time_ms / 1000

                self.measurement_number += 1

                # Обновление температуры на экране
                self.temperature_label.config(
                    text=f"{temperature:.2f} °C"
                )

                self.time_label.config(
                    text=f"Elapsed time: {time_seconds:.1f} s"
                )

                # Добавление точки на график
                self.graph.add_point(
                    time_seconds,
                    temperature
                )

                # Запись измерения в память
                self.logger.add_measurement(
                    self.measurement_number,
                    time_ms,
                    temperature
                )

                self.status_bar.config(
                    text=f"Measurements received: {self.measurement_number}"
                )

        except Exception as error:

            self.stop_measurement()

            messagebox.showerror(
                "Measurement error",
                str(error)
            )

            return

        # Следующее измерение через 1 секунду
        if self.measuring:
            self.root.after(
                1000,
                self.update_measurement
            )

    # -----------------------------------------
    # СОХРАНЕНИЕ CSV
    # -----------------------------------------

    def save_data(self):

        if not self.logger.measurements:

            messagebox.showwarning(
                "No data",
                "There are no measurements to save."
            )
            return

        os.makedirs("measurements", exist_ok=True)

        filename = filedialog.asksaveasfilename(
            title="Save measurements",
            initialdir=os.path.abspath("measurements"),
            initialfile="result.csv",
            defaultextension=".csv",
            filetypes=[
                ("CSV files", "*.csv")
            ]
        )

        if not filename:
            return

        try:

            saved_file = self.logger.save_to_csv(filename)

            messagebox.showinfo(
                "Saved",
                f"Data saved successfully:\n{saved_file}"
            )

        except Exception as error:

            messagebox.showerror(
                "Save error",
                str(error)
            )

    # -----------------------------------------
    # ОЧИСТКА ДАННЫХ
    # -----------------------------------------

    def clear_data(self):

        if self.measuring:

            messagebox.showwarning(
                "Warning",
                "Stop measurement before clearing data."
            )
            return

        self.graph.clear()
        self.logger.clear()

        self.measurement_number = 0
        self.measurement_origin = None

        self.temperature_label.config(
            text="--.-- °C"
        )

        self.time_label.config(
            text="Waiting for measurements..."
        )

        self.status_bar.config(
            text="Data cleared"
        )

    # -----------------------------------------
    # ЗАКРЫТИЕ ПРИЛОЖЕНИЯ
    # -----------------------------------------

    def close_application(self):

        if self.measuring:
            self.communication.send_command("STOP")

        self.communication.disconnect()

        self.root.destroy()


# ---------------------------------------------
# ЗАПУСК ПРОГРАММЫ
# ---------------------------------------------

if __name__ == "__main__":

    root = tk.Tk()

    app = TemperatureMonitor(root)

    root.mainloop()
