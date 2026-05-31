# Задание 3. Расширенная визуализация числовых и категориальных данных.

from datetime import datetime
from io import BytesIO
from pathlib import Path
import math
import warnings
import tkinter as tk
from tkinter import messagebox

from PIL import Image, ImageTk
from matplotlib import colormaps
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure

import dataset

project_folder = Path(__file__).resolve().parent
marker_style = "H"

numeric_columns = dataset.numeric_columns
category_columns = dataset.category_columns
available_columns = numeric_columns + category_columns

default_color_map = "cividis"
color_maps = [
    "viridis", "plasma", "inferno", "magma", "cividis",
    "Greys", "Purples", "Blues", "Greens", "Oranges",
    "Reds", "YlOrBr", "YlOrRd", "OrRd", "PuRd",
    "RdPu", "BuPu", "GnBu", "PuBu", "YlGnBu",
    "PuBuGn", "BuGn", "YlGn", "binary", "gist_yarg",
    "spring", "summer", "autumn", "winter",
]

x_column = numeric_columns[0]
y_column = numeric_columns[1]
current_color_map = default_color_map

canvas = None
shown_image = None
tk_image = None
color_choice = None
x_text = None
y_text = None
x_buttons = {}
y_buttons = {}


def make_palette(name, count):
    palette = colormaps[name]
    if count <= 1:
        return [palette(0.6)]
    return [palette(index / (count - 1)) for index in range(count)]


def figure_to_image(figure):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        figure.tight_layout()

    buffer = BytesIO()
    FigureCanvasAgg(figure).print_png(buffer)
    buffer.seek(0)
    return Image.open(buffer).convert("RGB")


def make_visual_image(x_name, y_name, color_map_name=default_color_map):
    figure = Figure(figsize=(8.2, 5.5), dpi=100)
    plot = figure.add_subplot(111)

    x_is_number = x_name in numeric_columns
    y_is_number = y_name in numeric_columns
    x_is_group = x_name in category_columns
    y_is_group = y_name in category_columns

    if x_is_number and y_is_number and x_name == y_name:
        values = dataset.df[x_name].dropna()
        plot.hist(values, bins=10, color=colormaps[color_map_name](0.65), edgecolor="black")
        plot.set_title(f"Гистограмма: {x_name}")
        plot.set_xlabel(x_name)
        plot.set_ylabel("Количество")
        plot.grid(True, axis="y")

    elif x_is_group and y_is_group and x_name == y_name:
        counts = dataset.df[x_name].value_counts().head(10)
        plot.pie(
            counts.values,
            labels=counts.index.astype(str),
            autopct="%1.1f%%",
            colors=make_palette(color_map_name, len(counts)),
        )
        plot.set_title(f"Круговая диаграмма: {x_name}")

    elif x_is_group:
        counts = dataset.df[x_name].value_counts().head(15)
        plot.bar(
            counts.index.astype(str),
            counts.values,
            color=make_palette(color_map_name, len(counts)),
            edgecolor="black",
        )
        plot.set_title(f"Столбчатая диаграмма: {x_name}")
        plot.set_xlabel(x_name)
        plot.set_ylabel("Количество")
        plot.tick_params(axis="x", labelrotation=45)
        plot.grid(True, axis="y")

    elif x_is_number and y_is_group:
        groups = dataset.df[y_name].value_counts().head(10).index
        values_by_group = []
        labels = []

        for group in groups:
            part = dataset.df.loc[dataset.df[y_name] == group, x_name].dropna()
            if not part.empty:
                values_by_group.append(part)
                labels.append(str(group))

        boxes = plot.boxplot(values_by_group, patch_artist=True)
        colors = make_palette(color_map_name, len(values_by_group))
        for box, color in zip(boxes["boxes"], colors):
            box.set_facecolor(color)

        plot.set_xticklabels(labels, rotation=45)
        plot.set_title(f"Коробочная диаграмма: {x_name} / {y_name}")
        plot.set_xlabel(y_name)
        plot.set_ylabel(x_name)
        plot.grid(True, axis="y")

    else:
        colors = dataset.df[y_name]
        plot.scatter(
            dataset.df[x_name],
            dataset.df[y_name],
            c=colors,
            cmap=color_map_name,
            marker=marker_style,
            alpha=0.72,
            edgecolors="black",
            linewidths=0.25,
        )
        plot.set_title("Диаграмма рассеяния")
        plot.set_xlabel(x_name)
        plot.set_ylabel(y_name)
        plot.grid(True)

    return figure_to_image(figure)


def update_buttons():
    for name, button in x_buttons.items():
        button.config(relief=tk.SUNKEN if name == x_column else tk.RAISED)
    for name, button in y_buttons.items():
        button.config(relief=tk.SUNKEN if name == y_column else tk.RAISED)

    if x_text is not None:
        x_text.config(text=f"X: {x_column}")
    if y_text is not None:
        y_text.config(text=f"Y: {y_column}")


def show_chart():
    global shown_image, tk_image, current_color_map

    if color_choice is not None:
        current_color_map = color_choice.get()

    shown_image = make_visual_image(x_column, y_column, current_color_map)
    tk_image = ImageTk.PhotoImage(shown_image)
    canvas.delete("all")
    canvas.create_image(0, 0, image=tk_image, anchor=tk.NW)
    update_buttons()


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
    for name in available_columns:
        button = tk.Button(parent, text=name, width=20, command=lambda value=name: set_y_column(value))
        button.pack(fill=tk.X, pady=1)
        y_buttons[name] = button


def make_x_buttons(parent):
    columns_in_row = 5
    rows = math.ceil(len(available_columns) / columns_in_row)

    for row_index in range(rows):
        row = tk.Frame(parent)
        row.pack(side=tk.TOP, anchor=tk.W)
        start = row_index * columns_in_row
        finish = start + columns_in_row

        for name in available_columns[start:finish]:
            button = tk.Button(row, text=name, width=16, command=lambda value=name: set_x_column(value))
            button.pack(side=tk.LEFT, padx=1, pady=1)
            x_buttons[name] = button


def main():
    global canvas, color_choice, x_text, y_text

    window = tk.Tk()
    window.title("Расширенная визуализация")

    top_panel = tk.Frame(window)
    top_panel.pack(side=tk.TOP, fill=tk.X, padx=6, pady=4)

    tk.Label(top_panel, text="Цветовая схема").pack(side=tk.LEFT, padx=4)
    color_choice = tk.StringVar(value=default_color_map)
    tk.OptionMenu(top_panel, color_choice, *color_maps, command=lambda value: show_chart()).pack(side=tk.LEFT)

    x_text = tk.Label(top_panel, text=f"X: {x_column}")
    x_text.pack(side=tk.LEFT, padx=12)
    y_text = tk.Label(top_panel, text=f"Y: {y_column}")
    y_text.pack(side=tk.LEFT, padx=12)

    tk.Button(top_panel, text="Сохранить", command=save_chart).pack(side=tk.RIGHT, padx=6)

    main_panel = tk.Frame(window)
    main_panel.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

    left_panel = tk.Frame(main_panel)
    left_panel.pack(side=tk.LEFT, fill=tk.Y, padx=6, pady=6)

    work_panel = tk.Frame(main_panel)
    work_panel.pack(side=tk.LEFT, padx=6, pady=6)

    canvas = tk.Canvas(work_panel, width=820, height=550, bg="white")
    canvas.pack(side=tk.TOP)

    bottom_panel = tk.Frame(work_panel)
    bottom_panel.pack(side=tk.TOP, fill=tk.X, pady=6)

    make_y_buttons(left_panel)
    tk.Label(bottom_panel, text="Ось X").pack(side=tk.TOP, anchor=tk.W)
    make_x_buttons(bottom_panel)

    show_chart()
    window.mainloop()


if __name__ == "__main__":
    main()
