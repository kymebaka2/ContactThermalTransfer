# Построение графика
#from collections import deque

#times = deque(maxlen=600)
#temperatures = deque(maxlen=600)


from collections import deque

import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


class TemperatureGraph:

    def __init__(self, parent):

        self.times = deque(maxlen=600)
        self.temperatures = deque(maxlen=600)

        # Создание области графика
        self.figure, self.ax = plt.subplots(figsize=(8, 4))

        self.ax.set_title("Temperature monitoring")
        self.ax.set_xlabel("Time (seconds)")
        self.ax.set_ylabel("Temperature (°C)")
        self.ax.grid(True)

        self.line, = self.ax.plot(
            [],
            [],
            linewidth=2,
            label="Temperature"
        )

        self.ax.legend()

        self.canvas = FigureCanvasTkAgg(
            self.figure,
            master=parent
        )

        self.canvas.get_tk_widget().pack(
            fill="both",
            expand=True
        )

    def add_point(self, time_seconds, temperature):

        self.times.append(time_seconds)
        self.temperatures.append(temperature)

        self.line.set_data(
            list(self.times),
            list(self.temperatures)
        )

        self.ax.relim()
        self.ax.autoscale_view()

        self.canvas.draw_idle()

    def clear(self):

        self.times.clear()
        self.temperatures.clear()

        self.line.set_data([], [])

        self.ax.relim()
        self.ax.autoscale_view()

        self.canvas.draw_idle()
