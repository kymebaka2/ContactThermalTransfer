# Сохранение изменений в CSV
#import csv

#file = open(
    #"result.csv",
    #"w",
    #newline="",
    #encoding="utf-8"
#)

#writer = csv.writer(file)
#writer.writerow([
    #"Number",
    #"Time_ms",
    #"Temparature_C"
#])

#writer.writerow([1, 1000, 24.85])
#writer.writerow([2, 2000, 24.92])

#file.flush()


import csv
import os


class DataLogger:

    def __init__(self):

        self.measurements = []

    def add_measurement(self, number, time_ms, temperature):

        self.measurements.append([
            number,
            time_ms,
            temperature
        ])

    def save_to_csv(self, filename=None):

        if not self.measurements:
            raise ValueError("No measurements to save.")

        if filename is None:

            os.makedirs("measurements", exist_ok=True)

            filename = os.path.join(
                "measurements",
                "result.csv"
            )

        with open(
            filename,
            "w",
            newline="",
            encoding="utf-8"
        ) as file:

            writer = csv.writer(file)

            writer.writerow([
                "Number",
                "Time_ms",
                "Temperature_C"
            ])

            writer.writerows(self.measurements)

        return filename

    def clear(self):

        self.measurements.clear()
