import csv
import json
from pathlib import Path

import matplotlib
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor


root = Path(__file__).resolve().parent
summary = json.loads((root / 'results/summary.json').read_text(encoding='utf-8'))

with (root / 'results/tables/01_diagnoses.csv').open(encoding='utf-8') as file:
    diagnoses = list(csv.DictReader(file))

with (root / 'results/tables/age_groups.csv').open(encoding='utf-8') as file:
    ages = list(csv.DictReader(file))

with (root / 'results/tables/monthly_2020.csv').open(encoding='utf-8') as file:
    months = list(csv.DictReader(file))

font_dir = Path(matplotlib.__file__).parent / 'mpl-data/fonts/ttf'
pdfmetrics.registerFont(TTFont('DejaVu', str(font_dir / 'DejaVuSans.ttf')))
pdfmetrics.registerFont(TTFont('DejaVuBold', str(font_dir / 'DejaVuSans-Bold.ttf')))

output = root / 'presentation.pdf'
pdf = canvas.Canvas(str(output), pagesize=(960, 540), pageCompression=1)
pdf.setTitle('Анализ метаданных снимков грудной клетки')
pdf.setAuthor('Учебный проект по инфраструктуре Big Data')

dark = '#20394c'
blue = '#4479a3'
gray = '#677783'
light = '#e6edf2'
orange = '#c37747'


def text(x, y, value, size=17, color=dark, bold=False):
    pdf.setFillColor(HexColor(color))
    pdf.setFont('DejaVuBold' if bold else 'DejaVu', size)
    pdf.drawString(x, y, str(value))


def footer(number):
    label = 'Источник: COVID-19 Chest X-Ray Dataset. Расчёты: analysis.ipynb'
    text(40, 24, label, 10, gray)
    pdf.linkURL('https://github.com/ieee8023/covid-chestxray-dataset', (40, 20, 660, 36))
    text(900, 24, number, 11, gray)


def title(heading, subtitle):
    text(40, 482, heading, 32, bold=True)
    text(40, 446, subtitle, 17, gray)


# Слайд 1. Схема работы.
title('Анализ метаданных снимков', 'Архитектура решения')

steps = [
    ('CSV', ['950 записей', 'Описания снимков']),
    ('PySpark', ['Проверка данных', 'Очистка и UDF']),
    ('Spark SQL', ['5 запросов', 'Топ-3 по возрасту']),
    ('Результаты', ['Parquet и CSV', 'Графики и выводы'])
]

for i, step in enumerate(steps):
    x = 40 + i * 230
    pdf.setFillColor(HexColor(light))
    pdf.rect(x, 296, 190, 105, stroke=0, fill=1)
    text(x + 14, 368, step[0], 22, bold=True)
    text(x + 14, 340, step[1][0], 14)
    text(x + 14, 318, step[1][1], 14)
    if i < 3:
        pdf.setStrokeColor(HexColor(blue))
        pdf.setLineWidth(2)
        pdf.line(x + 198, 348, x + 220, 348)
        pdf.line(x + 213, 354, x + 220, 348)
        pdf.line(x + 213, 342, x + 220, 348)

text(40, 248, 'Что делаем с данными', 21, bold=True)
text(40, 212, 'Возраст заполняем медианой.', 17)
text(40, 184, 'Неизвестные значения отмечаем отдельно.', 17)
text(40, 156, 'Неполные даты сохраняем без догадок.', 17)

text(530, 248, 'Что изучаем', 21, bold=True)
text(530, 212, 'Диагнозы, возраст и пол.', 17)
text(530, 184, 'Месяцы исследований и проекции.', 17)
text(530, 156, 'Основной анализ включает только рентген.', 16)

text(40, 76, 'Одна строка соответствует снимку. У пациента может быть несколько снимков.', 15, gray)
footer(1)
pdf.showPage()


# Слайд 2. Числа из результатов ноутбука.
title('Основные числа', 'Рентгеновские снимки после очистки')

text(40, 365, summary['xray_images'], 52, blue, True)
text(40, 332, 'снимков', 19)
text(250, 365, summary['xray_patients'], 52, blue, True)
text(250, 332, 'пациентов', 19)

percent = str(summary['covid_percent']).replace('.', ',')
text(40, 260, f'{percent}%', 42, blue, True)
text(40, 228, f"снимков с COVID-19: {summary['covid_images']}", 19)
text(40, 191, f"Возраст заполнен у {summary['xray_missing_age']} записей.", 17)
text(40, 162, f"Месяц известен у {summary['monthly_images']} из {summary['xray_images']} снимков.", 17)
text(40, 133, f"Медиана возраста: {summary['median_age']:g} лет.", 17)

text(530, 380, 'Диагноз', 17, bold=True)
text(832, 380, 'Снимки', 17, bold=True)
pdf.setStrokeColor(HexColor(light))
pdf.line(530, 366, 920, 366)

labels = {'COVID-19': 'COVID-19', 'Pneumonia': 'Другие пневмонии',
          'Unknown': 'Неизвестно', 'Normal': 'Без находок', 'Other': 'Другие болезни'}

for i, row in enumerate(diagnoses):
    y = 330 - i * 40
    text(530, y, labels[row['diagnosis']], 17)
    text(850, y, row['image_count'], 18, bold=True)

text(40, 76, 'Полных повторов строк нет. Отдельно сохранены 84 записи КТ.', 15, gray)
footer(2)
pdf.showPage()


# Слайд 3. Два графика и простые выводы.
title('Графики и выводы', 'Число снимков в наборе')
text(40, 403, 'Возрастные группы', 21, bold=True)
text(530, 403, 'Месяцы 2020 года', 21, bold=True)

age_values = [int(row['count']) for row in ages]
age_labels = ['0-17', '18-34', '35-49', '50-64', '65+', 'Заполнен']
max_age = max(age_values)
base_y = 218

for i, value in enumerate(age_values):
    x = 54 + i * 68
    height = value / max_age * 125
    pdf.setFillColor(HexColor(blue if i < 5 else '#a0a9b4'))
    pdf.rect(x, base_y, 44, height, stroke=0, fill=1)
    text(x + 4, base_y + height + 9, value, 13)
    text(x - 2, base_y - 23, age_labels[i], 12)

text(40, 166, 'Серый столбец: исходного возраста нет.', 13, gray)

month_values = [int(row['image_count']) for row in months]
covid_values = [int(row['covid_count']) for row in months]
max_month = max(month_values)

for tick in [0, max_month // 2, max_month]:
    y = base_y + tick / max_month * 125
    pdf.setStrokeColor(HexColor(light))
    pdf.line(556, y, 918, y)
    text(530, y - 4, tick, 11, gray)

for values, color in [(month_values, blue), (covid_values, orange)]:
    pdf.setStrokeColor(HexColor(color))
    pdf.setLineWidth(2)
    for i in range(11):
        x1 = 560 + i * 32
        x2 = 560 + (i + 1) * 32
        y1 = base_y + values[i] / max_month * 125
        y2 = base_y + values[i + 1] / max_month * 125
        pdf.line(x1, y1, x2, y2)

for i in range(12):
    text(554 + i * 32, base_y - 23, f'{i + 1:02d}', 11)

text(550, 166, 'Все диагнозы', 13, blue)
text(735, 166, 'COVID-19', 13, orange)
text(530, 144, 'Учтены только снимки с известным месяцем.', 12, gray)

text(40, 114, f"Среди известных возрастов больше всего снимков в группе {summary['largest_known_age_group']}.", 17)
text(40, 84, 'Даты часто неполные. По этому набору нельзя оценить ход эпидемии.', 17)
footer(3)
pdf.showPage()
pdf.save()
print('Презентация сохранена:', output)
