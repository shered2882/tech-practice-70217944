# Задание 2. Первичная точечная визуализация данных.

from datetime import datetime
from io import BytesIO
from pathlib import Path
import warnings
import tkinter as tk
from tkinter import messagebox

from PIL import Image, ImageTk
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure

import dataset

project_folder = Path(__file__).resolve().parent
marker_style = "H"
chart_columns = dataset.numeric_columns

x_column = chart_columns[0]
y_column = chart_columns[1]

canvas = None
shown_image = None
tk_image = None
x_buttons = {}
y_buttons = {}


def figure_to_image(figure):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        figure.tight_layout()

    buffer = BytesIO()
    FigureCanvasAgg(figure).print_png(buffer)
    buffer.seek(0)
    return Image.open(buffer).convert("RGB")


def make_scatter_image(x_name, y_name):
    figure = Figure(figsize=(7.8, 5.2), dpi=100)
    plot = figure.add_subplot(111)

    plot.scatter(
        dataset.df[x_name],
        dataset.df[y_name],
        marker=marker_style,
        alpha=0.68,
        edgecolors="black",
        linewidths=0.25,
    )
    plot.set_title("Диаграмма рассеяния")
    plot.set_xlabel(x_name)
    plot.set_ylabel(y_name)
    plot.grid(True)

    return figure_to_image(figure)


def mark_buttons():
    for name, button in x_buttons.items():
        button.config(relief=tk.SUNKEN if name == x_column else tk.RAISED)
    for name, button in y_buttons.items():
        button.config(relief=tk.SUNKEN if name == y_column else tk.RAISED)


def show_chart():
    global shown_image, tk_image

    shown_image = make_scatter_image(x_column, y_column)
    tk_image = ImageTk.PhotoImage(shown_image)
    canvas.delete("all")
    canvas.create_image(0, 0, image=tk_image, anchor=tk.NW)
    mark_buttons()


def set_x_column(name):
    global x_column
    x_column = name
    show_chart()


def set_y_column(name):
    global y_column
    y_column = name
    show_chart()


def save_chart():
    if shown_image is None:
        return

    file_name = datetime.now().strftime("graph%H_%M_%S.png")
    shown_image.save(project_folder / file_name)
    messagebox.showinfo("Сохранение", f"Файл сохранен: {file_name}")


def make_y_buttons(parent):
    tk.Label(parent, text="Ось Y").pack(fill=tk.X)
    for name in chart_columns:
        button = tk.Button(parent, text=name, width=18, command=lambda value=name: set_y_column(value))
        button.pack(fill=tk.X, pady=1)
        y_buttons[name] = button


def make_x_buttons(parent):
    tk.Label(parent, text="Ось X").pack(side=tk.LEFT, padx=4)
    for name in chart_columns:
        button = tk.Button(parent, text=name, width=13, command=lambda value=name: set_x_column(value))
        button.pack(side=tk.LEFT, padx=1, pady=1)
        x_buttons[name] = button


def main():
    global canvas

    window = tk.Tk()
    window.title("Точечная визуализация")

    left_panel = tk.Frame(window)
    left_panel.pack(side=tk.LEFT, fill=tk.Y, padx=6, pady=6)

    work_panel = tk.Frame(window)
    work_panel.pack(side=tk.LEFT, padx=6, pady=6)

    canvas = tk.Canvas(work_panel, width=780, height=520, bg="white")
    canvas.pack(side=tk.TOP)

    bottom_panel = tk.Frame(work_panel)
    bottom_panel.pack(side=tk.TOP, fill=tk.X, pady=6)

    make_y_buttons(left_panel)
    make_x_buttons(bottom_panel)
    tk.Button(bottom_panel, text="Сохранить", command=save_chart).pack(side=tk.RIGHT, padx=6)

    show_chart()
    window.mainloop()


if __name__ == "__main__":
    main()
