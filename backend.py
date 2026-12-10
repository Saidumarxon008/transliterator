from builtins import len, print, range, zip
import pandas as pd
import re
from pathlib import Path
from itertools import product
import streamlit as st
import pymupdf
#from PyPDF import PdfFileReader
#failed import import docx2txt
#failed import import docx

kiril = [
    'А', 'а', 'Б', 'б', 'В', 'в', 'Г', 'г',
    'Д', 'д', 'Е', 'е', 'Ё', 'ё', 'Ж', 'ж',
    'З', 'з', 'И', 'и', 'Й', 'й', 'К', 'к',
    'Л', 'л', 'М', 'м', 'Н', 'н', 'О', 'о',
    'П', 'п', 'Р', 'р', 'С', 'с', 'Т', 'т',
    'У', 'у', 'Ф', 'ф', 'Х', 'х', 'Ц', 'ц',
    'Ч', 'ч', 'Ш', 'ш', 
    #'Ъ', 'ъ', 'Ь', 'ь',
    'Э', 'э', 'Ю', 'ю', 'Я', 'я',
    'Ў', 'ў', 'Қ', 'қ', 'Ғ', 'ғ', 'Ҳ', 'ҳ'
]

lotin = [
    'A', 'a', 'B', 'b', 'V', 'v', 'G', 'g',
    'D', 'd', 'Ye', 'e', 'Yo', 'yo', 'J', 'j',
    'Z', 'z', 'I', 'i', 'Y', 'y', 'K', 'k',
    'L', 'l', 'M', 'm', 'N', 'n', 'O', 'o',
    'P', 'p', 'R', 'r', 'S', 's', 'T', 't',
    'U', 'u', 'F', 'f', 'X', 'x', 'Ts', 'ts',
    'Ch', 'ch', 'Sh', 'sh',
    #"", "", "", "", 
    'E', 'e', 'Yu', 'yu', 'Ya', 'ya',
    "Oʻ", "o‘", "Q", "q", "Gʻ", "gʻ", "H", "h"
]

uzbek = [
    'A', 'a', 'B', 'b', 'V', 'v', 'G', 'g',
    'D', 'd', 'E', 'e', 'Yo', 'yo', 'J', 'j',
    'Z', 'z', 'I', 'i', 'Y', 'y', 'K', 'k',
    'L', 'l', 'M', 'm', 'N', 'n', 'O', 'o',
    'P', 'p', 'R', 'r', 'S', 's', 'T', 't',
    'U', 'u', 'F', 'f', 'X', 'x', 'Ts', 'ts',
    'Ç', 'ç', 'Ş', 'ş',
#    "", "", "", "", 
    'E', 'e', 'Yu', 'yu', 'Ya', 'ya',
    'Ö', 'ö', 'Q', 'q', 'Ğ', 'ğ', 'H', 'h'
]


def kiril_to_lotin(text):
    text = re.sub(r"(?<=\s)Ц", 'S', text)
    text = re.sub(r"(?<=\s)ц", 's', text)
    text = re.sub(r"(?<=\s)e", 'ye', text)
    text = re.sub(r"(?<=\s)е", 'ye', text)
    text = re.sub('ъе', 'ye', text)
    text = re.sub(r'(?=\w)ъ', r'ʻ', text)
    text = re.sub(r'Ш(?=[А-ЯЁ])', 'SH', text)
    text = re.sub(r'Ч(?=[А-ЯЁ])', 'CH', text)
    text = re.sub(r'Я(?=[А-ЯЁ])', 'YA', text)
    text = re.sub(r'(?<=[А-ЯЁ])Я', 'YA', text)
    text = re.sub(r'Ц(?=[А-ЯЁ])', 'TS', text)
    text = re.sub(r'Е(?=[А-ЯЁ])', 'YE', text)
    text = re.sub(r'(?=[А-ЯЁ])Е', 'YE', text)
    text = re.sub(r'ь(?=\w)', '', text)
    for i in range(len(kiril)):
        text = text.replace(kiril[i], lotin[i])
    return text

def lotin_to_kiril(text):
    text = re.sub(r"\b(v|ob|ot|pod|raz|s)(ye|yo|yu|ya)", r"\1ъ\2", text, flags=re.IGNORECASE)
    text = re.sub(r"\b(ad|diz|in|inter|kon|kontr|pan|sub|tran)(ye|yo|yu|ya)", r"\1ъ\2", text, flags=re.IGNORECASE)
    text = re.sub(r"\b(kompyuter|premyera|karyera|intervyu|relyef|baryer|pavyon|medalyon|batalyon|bulon|shampinyon|pyesa|kuriyer|kuryer|atyelye|felyeton|vinyetka|minyatura|pavilyon|postalyon|shifonyer)(?=[a-zʻ]*\b)", lambda m: re.sub(r"([bcdfghjklmnpqrstvwxz])(y[aeiou])", r"\1ь\2", m.group(0), count=1, flags=re.IGNORECASE), text, flags=re.IGNORECASE)
    text = re.sub(r'\b(palto|albom|konsultatsiya|fakultet|asfalt|filtr|film|multfilm|kultura|impuls|rels|kalsiy|alpinist|buldog|buldozer|valyuta|devalvatsiya|emulsiya|falsifikatsiya|folklor|golf|insult|katapulta|konsul|kult|melxior|multiplikatsiya|penalti|pult|rezultat|salto|ultimatum|ultraviyole|vulkan|zelts)(?=[a-zʻ’\']*\b)',lambda m: m.group(0).replace('l', 'lь', 1),text,flags=re.IGNORECASE)
    text = re.sub(r'\b(sentabr|oktabr|noyabr|dekabr|iyun|iyul|aprel|lager|rul|nol|rol|parol|shtempel|sekretar|inventar|kalendar|monastir|pechat|neft|oblast|seld|portfel|model|otel|kokteyl|festival|gospital|ansambl|spektakl|binokl|[a-z]{3,}(?:tel|ost))(?=[a-zʻ’\']*\b)',r'\1ь',text,flags=re.IGNORECASE)
    text = re.sub(r'\b(kon|pis|men|bol|svad|xod|molot|pros|rez)(ki|mo|shevik|ba|bu|ba)\b',r'\1ь\2',text,flags=re.IGNORECASE)
    text = re.sub('TS', 'Ц', text)
    text = re.sub('Ts', 'Ц', text)
    text = re.sub('ts', 'ц', text) 
    text = re.sub('Sh', 'Ш', text)
    text = re.sub('SH', 'Ш', text)
    text = re.sub('sh', 'ш', text)
    text = re.sub('Oʻ', 'Ў', text)
    text = re.sub('o‘', 'ў', text)
    text = re.sub('oʻ', 'ў', text)
    text = re.sub('Gʻ', 'Ғ', text)
    text = re.sub('gʻ', 'ғ', text)
    text = re.sub('Ya', 'Я', text)
    text = re.sub('Yu', 'Ю', text)
    text = re.sub('CH', 'Ч', text)
    text = re.sub('yu', 'ю', text)
    text = re.sub('ye', 'е', text)
    text = re.sub('ya', 'я', text)
    text = re.sub('YA', 'Я', text)
    text = re.sub('Ya', 'Я', text)
    text = re.sub('(?<=[a-z])ʻ', 'ъ', text)
    text = re.sub(r"\bE", "Э", text)
    text = re.sub(r"\be", "э", text)
    for i in range(len(lotin)):
        text = text.replace(lotin[i], kiril[i])
    return text

def lotin_to_uzbek(text):
    text = re.sub('Sh', 'Ş', text)
    text = re.sub('SH', 'Ş', text)
    text = re.sub('sh', 'ş', text)  
    text = re.sub('CH', 'Ç', text)
    text = re.sub('Ch', 'Ç', text)
    text = re.sub('ch', 'ç', text)
    text = re.sub('oʻ', 'ö', text)
    text = re.sub("o'", 'ö', text)
    text = re.sub("O'", 'Ö', text)
    text = re.sub("G'", 'Ğ', text)
    text = re.sub("g'", "ğ", text)
    text = re.sub("o`", 'ö', text)
    text = re.sub("O`", 'Ö', text)
    text = re.sub("G`", 'Ğ', text)
    text = re.sub("g`", "ğ", text)
    for i in range(len(uzbek)):
        text = text.replace(lotin[i], uzbek[i])
    return text

def uzbek_to_lotin(text):
    text = re.sub(r'Ş(?=[A-Z])', 'SH', text)
    text = re.sub(r'Ç(?=[A-Z])', 'CH', text)
    for i in range(len(uzbek)):
        text = text.replace(uzbek[i], lotin[i])
    return text

def kiril_to_uzbek(text):
    text = re.sub(r"(?<=\s)Ц", 'S', text)
    text = re.sub(r"(?<=\s)ц", 's', text)
    text = re.sub('ъе', 'ye', text)
    text = re.sub(r'(?=\w)ъ', r'ʻ', text)
    text = re.sub(r"(?<=\s)e", 'ye', text)
    text = re.sub(r"(?<=\s)е", 'ye', text)
    text = re.sub(r'Ш(?=[А-ЯЁ])', 'Ş', text)
    text = re.sub(r'Ч(?=[А-ЯЁ])', 'Ç', text)
    text = re.sub(r'Я(?=[А-ЯЁ])', 'YA', text)
    text = re.sub(r'(?<=[А-ЯЁ])Я', 'YA', text)
    text = re.sub(r'Ц(?=[А-ЯЁ])', 'TS', text)
    text = re.sub(r'Е(?=[А-ЯЁ])', 'YE', text)
    text = re.sub(r'(?=[А-ЯЁ])Е', 'YE', text)
    text = re.sub(r'ь(?=\w)', '', text)
    for i in range(len(kiril)):
        text = text.replace(kiril[i], uzbek[i])
    return text

font_path = Path(__file__).resolve().parent / 'fonts' / 'ttf'

def classify_font(flags):
    is_bold = bool(flags & 16)
    is_italic = bool(flags & 2)

    return is_bold, is_italic

def choose_font_family(flags):
    is_monospaced = bool(flags & 8)
    is_serif = bool(flags & 4)

    if is_monospaced:
        return 'mono'
    elif is_serif:
        return 'serif'
    else:
        return 'sans'

def choose_font(span, text):
    family, is_bold, is_italic = detect_font_with_fallback(span)
    styles = {
        (False, False): 'regular',
        (True, False): 'bold',
        (False, True): 'italic',
        (True, True): 'bold_italic'
    }
    style = styles[(is_bold, is_italic)]

    font_path = font_files[family][style]

    font = pymupdf.Font(fontfile=str(font_path))

    if supports_text(font, text):
        return font_path
    else:
        return None

font_files = {
    'sans': {
        'regular': font_path / 'DejaVuSans.ttf',
        'bold': font_path / 'DejaVuSans-Bold.ttf',
        'italic': font_path / 'DejaVuSans-Oblique.ttf',
        'bold_italic': font_path / 'DejaVuSans-BoldOblique.ttf'
    },
    'mono': {
        'regular': font_path / 'DejaVuSansMono.ttf',
        'bold': font_path / 'DejaVuSansMono-Bold.ttf',
        'italic': font_path / 'DejaVuSansMono-Oblique.ttf',
        'bold_italic': font_path / 'DejaVuSansMono-BoldOblique.ttf'
    },
    'serif': {
        'regular': font_path / 'DejaVuSerif.ttf',
        'bold': font_path / 'DejaVuSerif-Bold.ttf',
        'italic': font_path / 'DejaVuSerif-Italic.ttf',
        'bold_italic': font_path / 'DejaVuSerif-BoldItalic.ttf'
    },
}

def detect_font_family(font_name):
    font_name = font_name.lower()

    if any(name in font_name for name in ('mono', 'courier', 'consolas')):
        return 'mono'
    elif any(name in font_name for name in ('serif', 'times', 'georgia')):
        return 'serif'
    elif any(name in font_name for name in ('sans', 'arial', 'helvetica', 'calibri')):
        return 'sans'
    else:
        return None

def detect_font_style(font_name):
    font_name = font_name.lower()

    is_bold = False
    is_italic = False
    bold_detected = False
    italic_detected = False

    if any(name in font_name for name in ('bold', 'semibold', 'black', 'heavy')):
        is_bold = True
        bold_detected = True
    
    if any(name in font_name for name in ('italic', 'ital', 'oblique')):
        is_italic = True
        italic_detected = True

    return is_bold, is_italic, bold_detected, italic_detected

def detect_font(font_name):
    family = detect_font_family(font_name)
    is_bold, is_italic, bold_detected, italic_detected = detect_font_style(font_name)
    return family, is_bold, is_italic, bold_detected, italic_detected

def detect_font_with_fallback(span):
    font_name = span['font']
    flags = span['flags']

    family, is_bold, is_italic, bold_detected, italic_detected = detect_font(font_name)
    flag_bold, flag_italic = classify_font(flags)

    if family is None:
        family = choose_font_family(flags)
    if not bold_detected:
        is_bold = flag_bold
    if not italic_detected:
        is_italic = flag_italic

    return family, is_bold, is_italic   

def supports_text(font, text):
    return all(font.has_glyph(ord(char)) for char in text)

def calculate_fontsize(rect, text, font, original_size):
    if not text:
        return original_size

    max_width_size = original_size * rect.width / font.text_length(
        text, fontsize=original_size
    )
    font_height = font.ascender - font.descender
    max_height_size = rect.height / font_height
    return min(max_width_size, max_height_size, original_size)
