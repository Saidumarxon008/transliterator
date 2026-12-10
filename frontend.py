from pathlib import Path
import io
import streamlit as st
import pymupdf
import openpyxl
import docx2txt as docx
from backend import kiril_to_lotin, kiril_to_uzbek, lotin_to_kiril, lotin_to_uzbek, uzbek_to_lotin, classify_font, detect_font_with_fallback, choose_font, font_files
st.set_page_config(
    page_title="Alifbo o‘zgartirgich",
    page_icon="🔤",
    layout="wide"
)

st.markdown(
    """
    <style>
    .st-key-output_text textarea {
        font-family: inherit !important;
        font-size: 18px !important;
        line-height: 1.5 !important;
        height: 250px !important;
    }

    .st-key-output_text label {
        font-size: 16px !important;
    }
    </style>
    """,
    unsafe_allow_html=True
    )

st.title("Alifbo o‘zgartirgich")
st.write("O‘zbekcha matnlarni turli alifbolarga o‘zgartiring")


col1, middle_col, col2 = st.columns([1, 0.5, 1])

if "source" not in st.session_state:
    st.session_state.source = "Kiril O‘zbek"

if "target" not in st.session_state:
    st.session_state.target = "Lotin O‘zbek"

def swap_languages():
    st.session_state.source, st.session_state.target = (
        st.session_state.target,
        st.session_state.source
    )
    
def file_import(upload_file, source, target):
    if upload_file is None:
        st.write("Yoki fayl yuklang.")
        return
    else:
        st.write(upload_file.type)
        if upload_file.type == 'text/plain':

            #Read the uploaded file
            file_content = upload_file.getvalue().decode('utf-8')

            #Convert the text
            if source == target:
                converted_text = file_content

            else:
                converter = converters.get((source, target))

                if converter:
                    converted_text = converter(file_content)
                else:
                    st.error("Bu yo'nalish qo'llab quvvatlanmaydi.")
                    return
            st.download_button(
                label='Yuklab olish', 
                data=converted_text, 
                file_name=f'{Path(upload_file.name).stem}_converted.txt',
                mime='text/plain'
            )
        elif upload_file.type == 'text/csv':

            #Read the uploaded file
            file_content = upload_file.getvalue().decode('utf-8')

            #Convert the text
            if source == target:
                converted_text = file_content

            else:
                converter = converters.get((source, target))

                if converter:
                    converted_text = converter(file_content)
                else:
                    st.error("Bu yo'nalish qo'llab quvvatlanmaydi.")
                    return
            st.download_button(
                label='Yuklab olish', 
                data=converted_text, 
                file_name=f'{Path(upload_file.name).stem}_converted.csv',
                mime='text/csv'
            )
#pdf need fixing
        elif upload_file.type == 'application/pdf':
            working_doc = pymupdf.open(stream=upload_file.getvalue(), filetype='pdf')
            converter = converters.get((source, target))
            font_path = Path(__file__).parent/'fonts'/'ttf'/'DejaVuSans.ttf'
            font = pymupdf.Font(fontfile=str(font_path))
            replacements = []

            for page in working_doc:
                page_data = page.get_text('dict')

                for block in page_data['blocks']:
                    if 'lines' not in block:
                        continue

                    for line in block['lines']:

                        for span in line['spans']:
                            original_text = span['text']

                            if original_text:
                                rect = pymupdf.Rect(span['bbox'])
                                converted_text = converter(original_text)
                                replacements.append((page, rect, converted_text))
                            
                            st.write(choose_font(span, original_text))
                            st.write("Original text:", original_text)
                            st.write("Converted text:", converted_text)
                            st.write("Original font size:", span["size"])

            for page, rect, converted_text in replacements:
                page.add_redact_annot(rect, fill=(1,1,1))

            for page in working_doc:
                page.apply_redactions(images=0, graphics=0)

            for page, rect, converted_text in replacements:
                test_rect = pymupdf.Rect(
                    rect.x0,
                    rect.y0,
                    rect.x1,
                    rect.y1 + 5
                )
                result = page.insert_textbox(
                    test_rect, 
                    converted_text,
                    fontname='myfont',
                    fontfile=str(font_path),
                    fontsize=7.7,
                    color=(0,0,0)
                )
                
                rect = pymupdf.Rect(span['bbox'])

                st.write('Text:', repr(converted_text))
                st.write('Rectangle width:', rect.width)
                st.write('Rectangle height:', rect.height)
                st.write('Font text width:', font.text_length(converted_text, fontsize=span['size']))
                st.write('Font size:', span['size'])

                max_width_size = span["size"] * rect.width / font.text_length(
                    converted_text,
                    fontsize=span["size"]
                )
                font_height = font.ascender - font.descender
                max_height_size = rect.height / font_height
                max_fontsize = min(max_width_size, max_height_size)
                st.write('font_height',font_height)
                st.write('max_width_size',max_width_size)
                st.write('max_height_size',max_height_size)
                st.write('max_fontsize',max_fontsize)
                st.write('result',result)

                if not span['text'].strip():
                    continue

            if result < 0:
                st.warning(f'Text did not fit: {converted_text}')

            pdf_bytes = working_doc.tobytes()
            working_doc.close()

            st.download_button(
                label = 'Yuklab olish',
                data = pdf_bytes,
                file_name=f'Path(upload_file.name)_converterd.pdf',
                mime = 'application/pdf'
            )
        elif upload_file.type == 'application/vnd.openxmlformats-officedocument.wordprocessingml.document':
            file_content = docx.process(upload_file) 
            #Convert the text
            if source == target:
                converted_text = file_content

            else:
                converter = converters.get((source, target))

                if converter:
                    converted_text = converter(file_content)
                else:
                    st.error("Bu yo'nalish qo'llab quvvatlanmaydi.")
                    return   
            st.download_button(
                label='Yuklab olish', 
                data=converted_text, 
                file_name=f'{Path(upload_file.name).stem}_converted.docx',
                mime='application/vnd.openxmlformats-officedocument.wordprocessingml.document'
            )
        elif upload_file.type == 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet':
            #Convert the text
            file_content = upload_file.getvalue()
            if source == target:
                converted_file = file_content
            else:
                converter = converters.get((source, target))
                if not converter:
                    st.error("Bu yo'nalish qo'llab quvvatlanmaydi.")
                    return 
                wb = openpyxl.load_workbook(upload_file)
                for sheet in wb.worksheets:
                    for row in sheet.iter_rows():
                        for cell in row:
                            if isinstance(cell.value, str) and cell.data_type != 'f':
                                cell.value = converter(cell.value)
            converted_file = io.BytesIO()
            wb.save(converted_file)
            converted_file.seek(0)
            
            st.download_button(
                label='Yuklab olish', 
                data=converted_file, 
                file_name=f'{Path(upload_file.name).stem}_converted.xlsx',
                mime='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
            )
        else:
            st.error("Bu fayl turi qo'llab quvvatlanmaydi")
            return
    
with col1:
    source = st.selectbox(
        "Shu alifbodan:",
        [
            "Kiril O‘zbek",
            "Lotin O‘zbek",
            "Yangi O‘zbek"
        ],
        key='source'
    )

with middle_col:
    st.write("")
    st.write("")
    st.button("⇄", help='Alifbolarni almashtirish', on_click=swap_languages)

with col2:
    target = st.selectbox(
        "Shu alifboga:",
        [
            "Kiril O‘zbek",
            "Lotin O‘zbek",
            "Yangi O‘zbek"
        ],
        key='target'
    )


converters = {
    ("Kiril O‘zbek", "Lotin O‘zbek"): kiril_to_lotin,

    ("Lotin O‘zbek", "Kiril O‘zbek"): lotin_to_kiril,

    ("Lotin O‘zbek", "Yangi O‘zbek"): lotin_to_uzbek,

    ("Yangi O‘zbek", "Lotin O‘zbek"): uzbek_to_lotin,

    ("Kiril O‘zbek", "Yangi O‘zbek"): kiril_to_uzbek,

    ("Yangi O‘zbek", "Kiril O‘zbek"):
        lambda text: lotin_to_kiril(uzbek_to_lotin(text))
}


live_text_area = st.components.v2.component(
    name="uzbek_live_text_area",

    html="""
        <label for="live-input">Matnni kiriting:</label>
        <textarea
            id="live-input"
            placeholder="Matn shu yerga kiritiladi..."
        ></textarea>
    """,

    css="""
        body {
            margin: 0;
            padding: 0;
            overflow: hidden;
        }

        label {
            display: block;
            margin-bottom: 8px;
            font-weight: 500;
            color: var(--st-text-color);
        }

        textarea {
            box-sizing: border-box;
            display: block;
            width: 100%;
            height: 250px;
            padding: 12px;
            resize: none;
            overflow-y: auto;
            font-family: inherit;
            font-size: 18px;
            line-height: 1.5;
            color: var(--st-text-color);
            background: var(--st-bg-color);
            border: 1px solid var(--st-border-color);
            border-radius: 8px;
        }
    """,
    js="""
        export default function({ parentElement, setStateValue }) {
            const textarea = parentElement.querySelector("#live-input");

            textarea.oninput = () => {
                setStateValue("text", textarea.value);
            };
        }
    """
)


with col1:
    input_result = live_text_area(
        default={"text": ""},
        on_text_change=lambda: None,
        key="live_input",
        height=300,
        width="stretch"
    )

    input_text = input_result.text or ""

with middle_col:
    uploaded_file = st.file_uploader("Fayl yuklash", accept_multiple_files=False, type=["txt", 'pdf', 'csv', 'xlsx', 'docx'], key="file_upload", on_change=lambda: None)
    if uploaded_file:
        file_import(uploaded_file, source, target)

with col2:
    if source == target:
        converted_text = input_text

    else:
        converter = converters.get((source, target))

        if converter:
            converted_text = converter(input_text)
        else:
            converted_text = ""

    st.text_area(
        "O‘zgartirilgan matn:",
        value=converted_text,
        height=250,
        disabled=True
    )