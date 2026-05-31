from io import StringIO
from pathlib import Path

import pandas as pd

project_folder = Path(__file__).resolve().parent
data_file = project_folder / "dataset.csv"
report_file = project_folder / "report.txt"

# Датасет загружается при импорте модуля.
df = pd.read_csv(data_file)

technical_columns = ["Unnamed: 0"]

numeric_columns = [
    "Year",
    "Import",
    "Export ",
    "Production",
    "Consumption",
]

category_columns = [
    "Domain Code",
    "Domain",
    "Area Code (M49)",
    "Area",
    "Element Code",
    "Item Code (CPC)",
    "Item",
    "Unit",
]


def build_report():
    report_lines = []

    report_lines.append("1. Размер датасета")
    report_lines.append(str(df.shape))
    report_lines.append("")

    report_lines.append("2. Информация о типах данных")
    info_text = StringIO()
    df.info(buf=info_text)
    report_lines.append(info_text.getvalue().strip())
    report_lines.append("")

    report_lines.append("3. Количество пропусков по колонкам")
    report_lines.append(str(df.isna().sum()))
    report_lines.append("")

    report_lines.append("4. Статистика по счетным колонкам")
    report_lines.append("Колонка> среднее медиана отклонение")
    for column in numeric_columns:
        average = df[column].mean()
        median = df[column].median()
        deviation = df[column].std()
        report_lines.append(f"{column}> {average:.2f}; {median:.2f}; {deviation:.2f}")
    report_lines.append("")

    report_lines.append("5. Частоты значений по категориальным колонкам")
    for column in category_columns:
        report_lines.append(f"Категориальная колонка: {column}")
        report_lines.append(str(df[column].value_counts()))
        report_lines.append("")

    return "\n".join(report_lines)


if __name__ == "__main__":
    text = build_report()
    print(text)
    report_file.write_text(text, encoding="utf-8")
