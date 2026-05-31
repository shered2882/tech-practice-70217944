# Задание 4. Визуализация с ручной разметкой.

from datetime import datetime
from pathlib import Path
import math
import tkinter as tk
from tkinter import colorchooser, messagebox

from PIL import ImageDraw, ImageTk

from data_visual import available_columns, color_maps, default_color_map, make_visual_image

project_folder = Path(__file__).resolve().parent

standard_width = 8
standard_color = "#154f2c"

x_column = "Year"
y_column = "Import"
current_color_map = default_color_map
line_color = standard_color
line_width = standard_width

paint_mode = False
mouse_pressed = False
shown_image = None
tk_image = None
image_before_line = None

window = None
canvas = None
paint_button = None
color_button = None
width_value = None
color_choice = None
x_text = None
y_text = None
x_buttons = {}
y_buttons = {}


def update_buttons():
    for name, button in x_buttons.items():
        button.config(relief=tk.SUNKEN if name == x_column else tk.RAISED)
    for name, button in y_buttons.items():
        button.config(relief=tk.SUNKEN if name == y_column else tk.RAISED)

    if x_text is not None:
        x_text.config(text=f"X: {x_column}")
    if y_text is not None:
        y_text.config(text=f"Y: {y_column}")


def show_image():
    global tk_image

    tk_image = ImageTk.PhotoImage(shown_image)
    canvas.delete("all")
    canvas.create_image(0, 0, image=tk_image, anchor=tk.NW)
    canvas.focus_set()


def redraw_chart():
    global shown_image, current_color_map, image_before_line

    disable_paint_mode()
    image_before_line = None

    if color_choice is not None:
        current_color_map = color_choice.get()

    shown_image = make_visual_image(x_column, y_column, current_color_map)
    show_image()
    update_buttons()


def set_x_column(name):
    global x_column
    x_column = name
    redraw_chart()


def set_y_column(name):
    global y_column
    y_column = name
    redraw_chart()


def switch_paint_mode():
    global paint_mode

    paint_mode = not paint_mode
    if paint_mode:
        paint_button.config(relief=tk.SUNKEN)
        canvas.config(cursor="pencil")
        canvas.focus_set()
    else:
        disable_paint_mode()


def disable_paint_mode(event=None):
    global paint_mode, mouse_pressed

    paint_mode = False
    mouse_pressed = False

    if paint_button is not None:
        paint_button.config(relief=tk.RAISED)
    if canvas is not None:
        canvas.config(cursor="")


def choose_line_color():
    global line_color

    selected = colorchooser.askcolor(color=line_color)[1]
    if selected:
        line_color = selected
        color_button.config(bg=line_color)
        canvas.focus_set()


def start_line(event):
    global mouse_pressed, image_before_line, line_width

    if not paint_mode or shown_image is None:
        return

    mouse_pressed = True
    image_before_line = shown_image.copy()
    line_width = int(width_value.get())
    paint_square(event.x, event.y)


def continue_line(event):
    if paint_mode and mouse_pressed:
        paint_square(event.x, event.y)


def finish_line(event):
    global mouse_pressed
    mouse_pressed = False
    canvas.focus_set()


def paint_square(x, y):
    if x < 0 or y < 0 or x >= shown_image.width or y >= shown_image.height:
        return

    radius = line_width // 2
    left = max(0, x - radius)
    top = max(0, y - radius)
    right = min(shown_image.width - 1, x + radius)
    bottom = min(shown_image.height - 1, y + radius)

    draw = ImageDraw.Draw(shown_image)
    draw.rectangle((left, top, right, bottom), fill=line_color)
    show_image()


def undo_line(event=None):
    global shown_image, image_before_line

    if image_before_line is None or mouse_pressed:
        return "break"

    shown_image = image_before_line.copy()
    image_before_line = None
    show_image()
    return "break"


def on_key_press(event):
    control_pressed = bool(event.state & 0x4)
    key = str(event.keysym).lower()
    char = str(event.char).lower()

    if control_pressed and (key in ("z", "cyrillic_ya") or char in ("z", "я", "\x1a")):
        return undo_line(event)
    return None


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
    global window, canvas, paint_button, color_button, width_value, color_choice, x_text, y_text

    window = tk.Tk()
    window.title("Графики с разметкой")

    top_panel = tk.Frame(window)
    top_panel.pack(side=tk.TOP, fill=tk.X, padx=6, pady=4)

    tk.Label(top_panel, text="Цветовая схема").pack(side=tk.LEFT, padx=4)
    color_choice = tk.StringVar(value=default_color_map)
    tk.OptionMenu(top_panel, color_choice, *color_maps, command=lambda value: redraw_chart()).pack(side=tk.LEFT)

    paint_button = tk.Button(top_panel, text="Рисовать", command=switch_paint_mode)
    paint_button.pack(side=tk.LEFT, padx=8)

    color_button = tk.Button(top_panel, width=3, bg=line_color, command=choose_line_color)
    color_button.pack(side=tk.LEFT, padx=4)

    tk.Label(top_panel, text="Толщина").pack(side=tk.LEFT, padx=4)
    width_value = tk.IntVar(value=standard_width)
    tk.Spinbox(top_panel, from_=1, to=30, width=4, textvariable=width_value).pack(side=tk.LEFT)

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

    canvas = tk.Canvas(work_panel, width=820, height=550, bg="white", takefocus=True)
    canvas.pack(side=tk.TOP)

    bottom_panel = tk.Frame(work_panel)
    bottom_panel.pack(side=tk.TOP, fill=tk.X, pady=6)

    make_y_buttons(left_panel)
    tk.Label(bottom_panel, text="Ось X").pack(side=tk.TOP, anchor=tk.W)
    make_x_buttons(bottom_panel)

    canvas.bind("<ButtonPress-1>", start_line)
    canvas.bind("<B1-Motion>", continue_line)
    canvas.bind("<ButtonRelease-1>", finish_line)
    canvas.bind("<Button-3>", disable_paint_mode)
    window.bind_all("<KeyPress>", on_key_press)

    redraw_chart()
    window.mainloop()


if __name__ == "__main__":
    main()
