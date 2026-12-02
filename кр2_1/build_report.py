"""Сборка отчёта Word из условий, листингов и фактического вывода Python."""

import ast
from contextlib import redirect_stdout
import importlib
from io import BytesIO, StringIO
import os
from pathlib import Path
import textwrap

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from docx.text.paragraph import Paragraph
from PIL import Image, ImageDraw, ImageFont

from report_content import PRACTICES


ROOT = Path(__file__).resolve().parent
DESTINATION = ROOT / "КР2 — практические работы 6–10.docx"


def font(name, size):
    windows = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"
    try:
        return ImageFont.truetype(str(windows / name), size)
    except OSError:
        return ImageFont.truetype("DejaVuSansMono.ttf", size)


def png(image):
    stream = BytesIO()
    image.save(stream, format="PNG")
    stream.seek(0)
    return stream


def terminal(text, command):
    lines = [command]
    for line in text.splitlines():
        lines.extend(textwrap.wrap(line, width=91, subsequent_indent="  ") or [""])
    face = font("consola.ttf", 28)
    width = max(880, int(max(face.getlength(line) for line in lines)) + 48)
    image = Image.new("RGB", (width, 58 + 36 * len(lines)), "#16212e")
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, width, 43), fill="#26394b")
    draw.text((22, 8), "Вывод Python", fill="#ffffff", font=font("consola.ttf", 22))
    for i, line in enumerate(lines):
        color = "#96e4be" if i == 0 else "#f0f3f6"
        draw.text((22, 50 + 36*i), line, fill=color, font=face)
    return png(image)


def maze_paths(maze, runs):
    cell, top = 43, 42
    image = Image.new("RGB", (760, 405), "white")
    draw = ImageDraw.Draw(image)
    for i, (name, color) in enumerate((("Манхэттен", "#75c3a6"), ("Евклид", "#89b9eb"))):
        start = 16 + 382*i
        draw.text((start, 7), name, fill="#192b3a", font=font("consola.ttf", 23))
        route = set(runs[i][0])
        for r, row in enumerate(maze, 1):
            for c, value in enumerate(row, 1):
                x, y = start+(c-1)*cell, top+(r-1)*cell
                fill = "#344252" if value == "#" else color if (r,c) in route else "#f6f7f9"
                draw.rectangle((x,y,x+cell,y+cell), fill=fill, outline="#aab4be")
                if value in "SG":
                    draw.text((x+15,y+9), value, fill="#152331", font=font("consola.ttf", 23))
    return png(image)


def workbook_images(number):
    doc = Document(next(ROOT.glob(f"Рабочая тетрадь_{number}_*.docx")))
    active = False
    images = []
    for element in doc.element.body:
        if not element.tag.endswith("}p"):
            continue
        para = Paragraph(element, doc)
        if para.text.strip() == "Задания для самостоятельной работы":
            active = True
        if para.text.strip() == "Требования к отчёту":
            break
        if active:
            for blip in element.xpath(".//a:blip"):
                images.append(BytesIO(doc.part.related_parts[blip.get(qn("r:embed"))].blob))
    assert len(images) == 3
    return images


def configure(doc):
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21), Cm(29.7)
    sec.left_margin = sec.right_margin = Cm(2.2)
    sec.top_margin, sec.bottom_margin = Cm(1.8), Cm(1.7)
    sec.footer_distance = Cm(.8)
    sec.different_first_page_header_footer = True
    for name in ("Normal", "Title", "Heading 1", "Heading 2", "Caption"):
        style = doc.styles[name]
        style.font.name = "Times New Roman"
        style.font.size = Pt({"Title": 22, "Heading 1": 17,
                              "Heading 2": 14, "Caption": 10}.get(name, 12))
        style.font.color.rgb = RGBColor.from_string("111111")
        fmt = style.paragraph_format
        fmt.space_after, fmt.line_spacing = Pt(6), 1.1
    for border in doc.styles["Title"].element.xpath("./w:pPr/w:pBdr/w:bottom"):
        border.set(qn("w:val"), "nil")
    code = doc.styles.add_style("Python", 1)
    code.font.name, code.font.size = "Consolas", Pt(9)
    code.paragraph_format.space_after = Pt(0)
    code.paragraph_format.line_spacing = Pt(11.5)
    footer = sec.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    field = OxmlElement("w:fldSimple")
    field.set(qn("w:instr"), "PAGE")
    footer._p.append(field)


def centered(doc, text, before=0, size=None, bold=False):
    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.space_before = Pt(before)
    run = paragraph.add_run(text)
    run.bold = bold
    if size:
        run.font.size = Pt(size)


def title_page(doc):
    centered(doc, "МИНОБРНАУКИ РОССИИ")
    centered(doc, "Федеральное государственное бюджетное образовательное учреждение высшего образования «МИРЭА — Российский технологический университет»")
    centered(doc, "Институт перспективных технологий и индустриального программирования")
    centered(doc, "Кафедра индустриального программирования")
    centered(doc, "КОНТРОЛЬНАЯ РАБОТА № 2", 118, 22, True)
    centered(doc, "по дисциплине «Алгоритмы и структуры данных»", 5, 14)
    centered(doc, "Практические работы № 6, 7, 8, 9 и 10", 0, 14)
    p = doc.add_paragraph("Выполнил: Герасимов Арсений, ЭФБО-16-25\nПроверила: Преснецова Виктория Юрьевна")
    p.paragraph_format.space_before = Pt(96)
    p.paragraph_format.left_indent = Cm(7)
    centered(doc, "Москва, 2026", 80)


def picture(doc, stream, width, max_height, caption):
    stream.seek(0)
    with Image.open(stream) as image:
        ratio = image.width / image.height
    stream.seek(0)
    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.space_after = Pt(1)
    paragraph.paragraph_format.keep_with_next = True
    paragraph.add_run().add_picture(stream, width=Cm(min(width, max_height*ratio)))
    p = doc.add_paragraph(caption, "Caption")
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER


def toc(doc, first, entries):
    paragraphs = [first]
    for label, page in entries:
        p = paragraphs[-1]
        p.paragraph_format.tab_stops.add_tab_stop(Cm(16.55), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
        p.add_run(f"{label}\t{page}")
        if (label, page) != entries[-1]:
            new = OxmlElement("w:p")
            p._p.addnext(new)
            paragraphs.append(Paragraph(new, doc))

    start = OxmlElement("w:fldChar")
    start.set(qn("w:fldCharType"), "begin")
    instruction = OxmlElement("w:instrText")
    instruction.set(qn("xml:space"), "preserve")
    instruction.text = r' TOC \o "1-1" \h '
    separate = OxmlElement("w:fldChar")
    separate.set(qn("w:fldCharType"), "separate")
    for element in reversed((start, instruction, separate)):
        run = OxmlElement("w:r")
        run.append(element)
        first._p.insert(1, run)
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    paragraphs[-1].add_run()._r.append(end)


def build():
    doc = Document()
    configure(doc)
    doc.core_properties.title = "Контрольная работа № 2. Практические работы 6–10"
    doc.core_properties.author = "Арсений Герасимов"
    page = 1

    def next_page():
        nonlocal page
        doc.add_page_break()
        page += 1

    def code_pages(title, source, lines):
        for i in range(0, len(lines), 48):
            next_page()
            suffix = " (продолжение)" if i else ""
            doc.add_heading(title + suffix, 2)
            doc.add_paragraph(source)
            doc.add_paragraph("\n".join(lines[i:i+48]), "Python")

    title_page(doc)
    next_page()
    doc.add_heading("Содержание", 0)
    placeholder = doc.add_paragraph()
    entries, helpers = [], []
    for number, (name, goal, theory, conclusion, tasks) in PRACTICES.items():
        next_page()
        header = f"Практическая работа № {number}. {name}"
        entries.append((header, page))
        doc.add_heading(header, 1)
        doc.add_heading("Цель работы", 2)
        doc.add_paragraph(goal)
        doc.add_heading("Теоретическое введение", 2)
        for paragraph in theory:
            doc.add_paragraph(paragraph)
        doc.add_heading("Вывод", 2)
        doc.add_paragraph(conclusion)

        module = importlib.import_module(f"practice{number:02}")
        file = Path(module.__file__)
        lines = file.read_text(encoding="utf-8").splitlines()
        nodes = [node for node in ast.parse("\n".join(lines)).body
                 if isinstance(node, ast.FunctionDef) and node.name.startswith("task")]
        helpers.append((file.name, lines[:nodes[0].lineno-1]))
        for i, (task, graph, node) in enumerate(zip(tasks, workbook_images(number), nodes), 1):
            name, condition, method, result = task
            next_page()
            doc.add_heading(f"{number}.{i} {name}", 2)
            doc.add_paragraph(condition)
            doc.add_paragraph(method)
            output = StringIO()
            with redirect_stdout(output):
                data = getattr(module, f"task{i}")()
            if (number, i) == (7, 2):
                graph = maze_paths(*data)
                label = "Пути A* на исходном лабиринте"
                maximum = 5.1
            else:
                label = f"Исходные данные из рабочей тетради № {number}"
                maximum = 6.4
            picture(doc, graph, 13.4, maximum, f"Рисунок {number}.{i}а. {label}")
            command = f">>> practice{number:02}.task{i}()"
            picture(doc, terminal(output.getvalue(), command), 16.4, 10.1,
                    f"Рисунок {number}.{i}б. Вывод программы")
            doc.add_paragraph(result)
            code_pages(f"{number}.{i} Листинг программы", f"{file.name}, функция task{i}",
                       lines[node.lineno-1:node.end_lineno])

    next_page()
    title = "Приложение. Общие функции и запуск"
    entries.append((title, page))
    doc.add_heading(title, 1)
    doc.add_paragraph("Запуск всех заданий из корня проекта: python -X utf8 кр2_1/solve.py. Можно передать номер работы от 6 до 10. Решения используют стандартную библиотеку Python. Ниже приведены общие функции, которые вызываются в листингах заданий.")
    for name, lines in helpers + [("solve.py", (ROOT / "solve.py").read_text(encoding="utf-8").splitlines())]:
        code_pages(name, "Код модуля", lines)

    toc(doc, placeholder, entries)
    doc.save(DESTINATION)
    print(f"{DESTINATION.name}: запланировано страниц — {page}")
    for title, start in entries:
        print(start, title)


if __name__ == "__main__":
    build()
