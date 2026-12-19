import base64
import json
from html import escape
from pathlib import Path

import streamlit as st

from security import sanitize_filename, validate_upload

from file_processor import extract_text, get_file_type
from engineering_analysis import (
    analyze_pdf_drawing,
    analyze_excel_schedule,
    compare_drawing_with_workbook,
)
from engineering_insights import (
    analyze_workbook_quality,
    compare_engineering_markers,
    extract_engineering_markers,
)
from ai_engine import (
    CHAT_MODEL,
    retrieve_from_documents,
    stream_answer,
)
from database import (
    initialize_database,
    create_user,
    authenticate_user,
    add_document,
    get_documents,
    get_document,
    get_document_contents,
    count_readable_documents,
    delete_document,
    search_documents,
)

BASE_DIR = Path(__file__).resolve().parent
APP_ICON = BASE_DIR / "assets" / "documind.png"

st.set_page_config(
    page_title="DocuMind AI",
    page_icon=str(APP_ICON) if APP_ICON.is_file() else None,
    layout="wide",
    initial_sidebar_state="expanded",
)

regular_font = BASE_DIR / "assets" / "fonts" / "Vazirmatn-Regular.woff2"
bold_font = BASE_DIR / "assets" / "fonts" / "Vazirmatn-Bold.woff2"

regular_base64 = base64.b64encode(regular_font.read_bytes()).decode()
bold_base64 = base64.b64encode(bold_font.read_bytes()).decode()

st.markdown(f"""
<style>
@font-face {{
    font-family: 'Vazirmatn';
    src: url(data:font/woff2;base64,{regular_base64}) format('woff2');
    font-weight: 400;
}}

@font-face {{
    font-family: 'Vazirmatn';
    src: url(data:font/woff2;base64,{bold_base64}) format('woff2');
    font-weight: 700;
}}

html, body, [data-testid="stApp"] {{
    font-family: 'Vazirmatn', sans-serif !important;
    font-size: 16px;
    direction: rtl !important;
    text-align: right !important;
}}

[data-testid="stAppViewContainer"],
[data-testid="stSidebar"],
[data-testid="stMain"] {{
    direction: rtl !important;
}}

[data-testid="stMarkdownContainer"],
[data-testid="stWidgetLabel"],
[data-testid="stExpander"],
[data-testid="stFileUploader"],
[data-testid="stChatMessage"] {{
    direction: rtl !important;
    text-align: right !important;
    font-family: 'Vazirmatn', sans-serif !important;
}}

.stTextInput input,
.stTextArea textarea,
.stButton button,
[data-testid="stChatInput"] textarea {{
    font-family: 'Vazirmatn', sans-serif !important;
    font-size: 16px !important;
    direction: rtl !important;
    text-align: right !important;
}}

h1, h2, h3 {{
    font-family: 'Vazirmatn', sans-serif !important;
}}

h1 {{ font-size: 30px !important; font-weight: 700 !important; }}
h2 {{ font-size: 25px !important; font-weight: 700 !important; }}
h3 {{ font-size: 21px !important; font-weight: 700 !important; }}

/* Professional DocuMind visual system */
:root {{
    color-scheme: dark;
    --dm-border: rgba(148, 163, 184, .16);
    --dm-muted: #9aa4b7;
    --dm-accent: #8b7cf6;
}}
[data-testid="stAppViewContainer"] {{
    background: radial-gradient(ellipse at 12% 0%, rgba(103,80,210,.13), transparent 34%), linear-gradient(180deg,#0b0d14 0%,#0e1220 100%);
}}
[data-testid="stHeader"] {{ background: rgba(11,13,20,.72); }}
[data-testid="stMain"] > div {{ padding-top: 1.8rem; }}
[data-testid="stSidebar"] {{ background: #0d111c; border-left: 1px solid var(--dm-border); }}
[data-testid="stSidebar"] > div {{ padding: 1.35rem 1rem; }}
[data-testid="stSidebar"] h1 {{ font-size: 1.35rem !important; letter-spacing: -.4px; }}
h1,h2,h3 {{ color: #f4f5fb !important; letter-spacing: -.35px; }}
p,label,[data-testid="stCaptionContainer"] {{ color: #c1c8d6; }}
[data-testid="stMetric"] {{
    background: linear-gradient(145deg,rgba(23,29,46,.96),rgba(17,21,34,.96));
    border: 1px solid var(--dm-border); border-radius: 14px; padding: 15px 18px;
}}
[data-testid="stMetricLabel"] {{ color: var(--dm-muted) !important; }}
[data-testid="stMetricValue"] {{ color: #f5f6fc !important; }}
[data-testid="stTabs"] [data-baseweb="tab-list"] {{ gap: 8px; border-bottom: 1px solid var(--dm-border); }}
[data-testid="stTabs"] button[role="tab"] {{ border-radius: 9px 9px 0 0; padding: 10px 18px; color: #aeb7c9; font-weight: 600; }}
[data-testid="stTabs"] button[aria-selected="true"] {{ color: #dcd7ff !important; border-bottom: 2px solid var(--dm-accent) !important; }}
.stButton > button,.stFormSubmitButton > button,.stDownloadButton > button {{
    border-radius: 10px; min-height: 42px; border: 1px solid var(--dm-border);
    font-weight: 600; transition: border-color .18s ease,background .18s ease,transform .18s ease;
}}
.stButton > button:hover,.stDownloadButton > button:hover {{ border-color: rgba(139,124,246,.7); }}
.stButton > button[kind="primary"],.stFormSubmitButton > button[kind="primary"] {{
    background: linear-gradient(135deg,#8171f1,#6554d8); border: 1px solid rgba(184,174,255,.28); color: white;
}}
.stTextInput input,.stTextArea textarea,[data-testid="stChatInput"] textarea,[data-baseweb="select"] > div {{
    background: #111725 !important; border: 1px solid var(--dm-border) !important;
    border-radius: 10px !important; color: #f1f3fa !important;
}}
.stTextInput input:focus,.stTextArea textarea:focus {{ border-color: var(--dm-accent) !important; box-shadow: 0 0 0 1px var(--dm-accent) !important; }}
[data-testid="stExpander"] {{ background: rgba(17,22,36,.82); border: 1px solid var(--dm-border); border-radius: 12px; margin-bottom: 9px; overflow: hidden; }}
[data-testid="stExpander"] summary {{ font-weight: 600; }}
[data-testid="stFileUploader"] section {{ background: rgba(17,22,36,.72); border: 1px dashed rgba(139,124,246,.42); border-radius: 13px; }}
[data-testid="stChatMessage"] {{ background: rgba(19,25,40,.88); border: 1px solid var(--dm-border); border-radius: 14px; padding: 14px 16px; margin-bottom: 12px; }}
[data-testid="stChatInput"] {{ border-color: rgba(139,124,246,.35) !important; border-radius: 13px !important; }}
[data-testid="stAlert"] {{ border-radius: 11px; }}
hr {{ border-color: var(--dm-border) !important; }}
small,.stCaption {{ color: var(--dm-muted) !important; }}
@media (max-width: 700px) {{
    [data-testid="stMain"] > div {{ padding: 1rem .75rem 2rem; }}
    h1 {{ font-size: 25px !important; }} h2 {{ font-size: 21px !important; }}
    [data-testid="stMetric"] {{ padding: 11px 12px; }}
    [data-testid="stTabs"] button[role="tab"] {{ padding: 9px 11px; }}
}}

/* Documents dashboard refresh */
.dm-page-intro {{ margin-bottom: 1.1rem; }}
.dm-eyebrow {{ color: #a99cff; font-size: .82rem; font-weight: 700; letter-spacing: .04em; }}
.dm-upload-title {{ font-size: 1.08rem; font-weight: 700; color: #f5f3ff; margin-bottom: .25rem; }}
.dm-muted {{ color: #a6acc0; font-size: .9rem; }}
.dm-file-chip {{ display: inline-block; margin: .45rem .2rem 0 0; padding: .24rem .65rem; border: 1px solid rgba(155,137,255,.25); border-radius: 999px; color: #d9d2ff; background: rgba(124,103,230,.10); font-size: .78rem; }}
.dm-table-head {{ color: #9da6bb; font-size: .82rem; font-weight: 700; padding: .2rem .35rem .55rem; }}
.dm-doc-name {{ color: #f3f4fb; font-weight: 700; overflow-wrap: anywhere; }}
.dm-doc-meta {{ color: #929bb0; font-size: .78rem; }}
[data-testid="stSidebar"] [role="radiogroup"] {{ gap: .35rem; }}
[data-testid="stSidebar"] [role="radiogroup"] label {{ padding: .65rem .8rem; border-radius: 10px; border: 1px solid transparent; }}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {{ background: rgba(130,111,239,.16); border-color: rgba(153,137,255,.25); }}
[data-testid="stFileUploader"] section {{ min-height: 185px; justify-content: center; }}
[data-testid="stFileUploader"] section small {{ color: #a9a2c8 !important; }}
[data-testid="stVerticalBlockBorderWrapper"] {{ border-color: rgba(148,137,190,.18) !important; background: rgba(15,18,31,.72); border-radius: 15px; }}
[data-testid="stMain"] .stButton button {{ min-height: 40px; }}
@media (max-width: 700px) {{
  .dm-table-head {{ display: none; }}
  [data-testid="stFileUploader"] section {{ min-height: 150px; }}
}}
</style>
""", unsafe_allow_html=True)

MIME_TYPES = {
    ".pdf": "application/pdf",
    ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    ".xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    ".pptx": "application/vnd.openxmlformats-officedocument.presentationml.presentation",
    ".txt": "text/plain",
    ".md": "text/markdown",
    ".csv": "text/csv",
    ".rtf": "application/rtf",
    ".log": "text/plain",
}

SUGGESTIONS = [
    "خلاصه این متن چیست؟",
    "نکات اصلی را فهرست کن",
    "این سند درباره چیست؟",
]

initialize_database()

if "user" not in st.session_state:
    st.session_state.user = None


def logout():
    st.session_state.clear()


def format_size(size):
    size = size or 0

    if size < 1024:
        return f"{size} بایت"

    if size < 1024 * 1024:
        return f"{size / 1024:.1f} کیلوبایت"

    return f"{size / (1024 * 1024):.1f} مگابایت"


def document_label(document):
    kind = (document["file_type"] or "").lstrip(".") or "فایل"
    return (
        f"{document['filename']}  ·  {kind}  ·  "
        f"{format_size(document['file_size'])}"
    )


def render_sources(sources):
    if not sources:
        return

    with st.expander(f"منابع پاسخ ({len(sources)})"):
        for source in sources:
            st.markdown(f"**{source['label']}**")
            st.write(source["text"])


def show_auth_page():
    st.title("DocuMind AI")
    st.subheader("دستیار هوشمند اسناد")
    st.write("برای استفاده از برنامه وارد حساب خودت شو.")

    login_tab, register_tab = st.tabs(["ورود", "ثبت‌نام"])

    with login_tab:
        with st.form("login_form"):
            username = st.text_input("نام کاربری", key="login_username")
            password = st.text_input(
                "رمز عبور",
                type="password",
                key="login_password",
            )
            submitted = st.form_submit_button(
                "ورود به حساب",
                type="primary",
            )

            if submitted:
                user = authenticate_user(username, password)

                if user:
                    st.session_state.user = user
                    st.rerun()
                else:
                    st.error("نام کاربری یا رمز عبور اشتباه است.")

    with register_tab:
        with st.form("register_form"):
            new_username = st.text_input(
                "نام کاربری جدید",
                key="register_username",
            )
            new_password = st.text_input(
                "رمز عبور جدید (حداقل ۱۲ کاراکتر)",
                type="password",
                key="register_password",
            )
            confirm_password = st.text_input(
                "تکرار رمز عبور",
                type="password",
                key="confirm_password",
            )
            submitted = st.form_submit_button(
                "ساخت حساب",
                type="primary",
            )

            if submitted:
                if new_password != confirm_password:
                    st.error("رمز عبور و تکرار آن یکسان نیستند.")
                else:
                    success, message = create_user(new_username, new_password)

                    if success:
                        user = authenticate_user(new_username, new_password)

                        if user:
                            st.session_state.user = user
                            st.rerun()
                        else:
                            st.success(message)
                    else:
                        st.error(message)


def show_library(user_id):
    documents = get_documents(user_id)
    total_size = sum((document["file_size"] or 0) for document in documents)

    st.markdown(
        '<div class="dm-page-intro"><div class="dm-eyebrow">DOCUMIND / LIBRARY</div>'
        '<h1>کتابخانه اسناد</h1>'
        '<div class="dm-muted">فایل‌هایت را بارگذاری، مدیریت و برای جست‌وجوی هوشمند آماده کن.</div></div>',
        unsafe_allow_html=True,
    )

    metric_cols = st.columns(3)
    metric_cols[0].metric("تعداد کل اسناد", len(documents))
    metric_cols[1].metric("حجم ذخیره‌شده", format_size(total_size))
    metric_cols[2].metric("مدل هوش مصنوعی", CHAT_MODEL)

    with st.container(border=True):
        st.markdown('<div class="dm-upload-title">بارگذاری اسناد جدید</div>', unsafe_allow_html=True)
        st.markdown(
            '<div class="dm-muted">فایل‌ها را بکش و در کادر رها کن یا برای انتخاب، روی دکمه مرور کلیک کن.</div>'
            '<span class="dm-file-chip">PDF</span><span class="dm-file-chip">DOCX</span>'
            '<span class="dm-file-chip">XLSX</span><span class="dm-file-chip">PPTX</span>'
            '<span class="dm-file-chip">TXT</span><span class="dm-file-chip">MD</span>'
            '<span class="dm-file-chip">CSV</span><span class="dm-file-chip">RTF</span>'
            '<span class="dm-file-chip">LOG</span>',
            unsafe_allow_html=True,
        )

        if "uploader_nonce" not in st.session_state:
            st.session_state.uploader_nonce = 0

        uploaded_files = st.file_uploader(
            "فایل‌ها را اینجا رها کن یا انتخاب کن",
            type=["pdf", "docx", "xlsx", "pptx", "txt", "md", "csv", "rtf", "log"],
            accept_multiple_files=True,
            max_upload_size=25,
            key=f"uploader_{st.session_state.uploader_nonce}",
            label_visibility="collapsed",
        )

        upload_col, hint_col = st.columns([1, 2], vertical_alignment="center")
        with upload_col:
            save_clicked = st.button(
                "پردازش و افزودن به کتابخانه",
                type="primary",
                use_container_width=True,
                disabled=not uploaded_files,
            )
        with hint_col:
            st.caption("حداکثر حجم هر فایل: ۲۵ مگابایت · فایل‌ها به حساب کاربری شما اختصاص دارند.")

        if save_clicked:
            saved_count = 0
            warnings = []

            for uploaded_file in uploaded_files or []:
                try:
                    file_bytes = uploaded_file.getvalue()
                    file_name, file_size = validate_upload(uploaded_file.name, file_bytes)

                    try:
                        extracted_text, page_count = extract_text(file_name, file_bytes)
                    except ValueError as error:
                        extracted_text = ""
                        page_count = 0
                        warnings.append(f"{file_name}: {error}")

                    add_document(
                        filename=file_name,
                        content=extracted_text,
                        page_count=page_count,
                        user_id=user_id,
                        file_data=file_bytes,
                        file_type=get_file_type(file_name),
                        file_size=file_size,
                    )
                    saved_count += 1

                except Exception as error:
                    warnings.append(f"{uploaded_file.name}: {error}")

            if saved_count:
                st.session_state.notice = f"{saved_count} فایل با موفقیت به کتابخانه اضافه شد."
                st.session_state.notice_warn = warnings
                st.session_state.uploader_nonce += 1
                st.rerun()
            else:
                for warning in warnings:
                    st.error(warning)

    st.markdown("")
    title_col, search_col = st.columns([1.2, 1], vertical_alignment="bottom")
    with title_col:
        st.subheader("اسناد شما")
        st.caption("مدیریت و مشاهده فایل‌های ذخیره‌شده")
    with search_col:
        search_query = st.text_input(
            "جست‌وجو",
            placeholder="جست‌وجو بر اساس نام یا متن سند…",
            label_visibility="collapsed",
            key="document_search",
        )

    visible = search_documents(search_query.strip(), user_id) if search_query.strip() else documents

    if not visible:
        if search_query.strip():
            st.info("سندی با این عبارت پیدا نشد.")
        else:
            st.info("هنوز سندی به کتابخانه اضافه نشده است. از بخش بالا اولین فایل را بارگذاری کن.")
        return

    header_cols = st.columns([3.2, 1.1, 1.1, 1.5, 0.8])
    headings = ["نام فایل", "نوع", "صفحات", "تاریخ ثبت", "عملیات"]
    for column, heading in zip(header_cols, headings):
        column.markdown(f'<div class="dm-table-head">{heading}</div>', unsafe_allow_html=True)

    for document in visible:
        with st.container(border=True):
            row = st.columns([3.2, 1.1, 1.1, 1.5, 0.8], vertical_alignment="center")
            with row[0]:
                safe_filename = escape(str(document["filename"]))
                st.markdown(f'<div class="dm-doc-name">{safe_filename}</div>', unsafe_allow_html=True)
                st.markdown(
                    f'<div class="dm-doc-meta">{format_size(document["file_size"] or 0)}</div>',
                    unsafe_allow_html=True,
                )
            with row[1]:
                st.caption((document["file_type"] or "نامشخص").replace(".", "").upper())
            with row[2]:
                st.caption(str(document["page_count"] or "—"))
            with row[3]:
                st.caption(str(document["created_at"] or "—"))
            with row[4]:
                if st.button("حذف", key=f"delete_{document['id']}", help="حذف این سند"):
                    delete_document(document["id"], user_id)
                    st.session_state.notice = "سند حذف شد."
                    st.rerun()

            with st.expander("مشاهده جزئیات و محتوای سند", expanded=False):
                full_document = get_document(document["id"], user_id)
                if not full_document:
                    st.warning("این سند دیگر در دسترس نیست.")
                    continue

                file_data = full_document.get("file_data")
                extracted_text = full_document.get("content") or ""

                if full_document.get("page_count"):
                    st.caption(f'تعداد صفحات: {full_document["page_count"]}')

                if file_data and full_document.get("file_type") == ".pdf":
                    try:
                        st.pdf(
                            bytes(file_data),
                            height=480,
                        )
                    except st.errors.StreamlitAPIException:
                        st.warning(
                            "نمایشگر PDF نصب نیست. برای فعال‌سازی آن، وابستگی‌های پروژه را دوباره نصب کن:"
                        )
                        st.code('python -m pip install "streamlit[pdf]==1.66.1"', language="bash")
                        st.caption("می‌توانی فایل اصلی PDF را از دکمه دانلود پایین همین بخش دریافت کنی.")

                if extracted_text.strip():
                    st.text_area(
                        "متن استخراج‌شده",
                        value=extracted_text,
                        height=250,
                        disabled=True,
                        key=f"document_{document['id']}",
                    )
                else:
                    st.info("متنی از این فایل استخراج نشده است.")

                if file_data:
                    # Do not emit a download link during normal library rendering.
                    # Streamlit executes expander contents even while the expander is
                    # collapsed, and download managers may inspect rendered links.
                    download_ready_key = f"download_ready_{document['id']}"

                    if not st.session_state.get(download_ready_key, False):
                        if st.button(
                            "نمایش گزینه دانلود",
                            key=f"prepare_download_{document['id']}",
                            help="برای جلوگیری از شروع ناخواسته دانلود، ابتدا این گزینه را فعال کن.",
                        ):
                            st.session_state[download_ready_key] = True
                            st.rerun()
                    else:
                        st.download_button(
                            label="دانلود فایل اصلی",
                            data=bytes(file_data),
                            file_name=full_document["filename"],
                            mime=MIME_TYPES.get(full_document["file_type"], "application/octet-stream"),
                            key=f"download_{document['id']}",
                            on_click="ignore",
                            use_container_width=False,
                        )



def show_chat(user_id):
    documents = get_documents(user_id)

    with st.container(horizontal=True, vertical_alignment="center"):
        st.header("پرسش از اسناد")

        if st.session_state.get("chat_messages") and st.button(
            "پاک کردن گفتگو",
        ):
            st.session_state.chat_messages = []
            st.session_state.pop("suggestion_pills", None)
            st.rerun()

    st.caption(
        f"پاسخ‌ها با مدل محلی {CHAT_MODEL} و فقط از متن اسناد ساخته می‌شوند."
    )

    if not documents:
        st.info("ابتدا از زبانه اسناد یک فایل اضافه کن.")
        return

    if "chat_messages" not in st.session_state:
        st.session_state.chat_messages = []

    if len(documents) == 1:
        mode = "این سند"
        selected_id = documents[0]["id"]
        st.caption(f"گفتگو با {documents[0]['filename']}")
    else:
        mode = st.segmented_control(
            "محدوده پاسخ",
            options=["این سند", "همه اسناد"],
            default="این سند",
            required=True,
            key="ai_scope_mode",
        )
        selected_id = None

        if mode == "این سند":
            ids = [document["id"] for document in documents]

            if st.session_state.get("ai_document_id") not in ids:
                st.session_state["ai_document_id"] = ids[0]

            selected_id = st.selectbox(
                "سند",
                options=ids,
                format_func=lambda doc_id: next(
                    document["filename"]
                    for document in documents
                    if document["id"] == doc_id
                ),
                key="ai_document_id",
            )
        else:
            st.caption("پاسخ از متن همه اسناد این حساب جمع می‌شود.")

    scope_key = f"{mode}:{selected_id if mode == 'این سند' else 'all'}"

    if st.session_state.get("chat_scope") != scope_key:
        st.session_state.chat_scope = scope_key
        st.session_state.chat_messages = []
        st.session_state.pop("suggestion_pills", None)

    readable = count_readable_documents(
        user_id,
        selected_id if mode == "این سند" else None,
    )

    for message in st.session_state.chat_messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            render_sources(message.get("sources"))

    prompt = None

    if readable == 0:
        st.warning("متن قابل پردازشی در سندهای انتخاب‌شده وجود ندارد.")
    elif not st.session_state.chat_messages:
        suggestions = st.empty()
        selected = suggestions.pills(
            "پیشنهاد سؤال",
            SUGGESTIONS,
            label_visibility="collapsed",
            key="suggestion_pills",
        )

        if selected:
            prompt = selected
            suggestions.empty()

    typed = st.chat_input(
        "سؤالت را درباره اسناد بنویس",
        submit_mode="stop",
        disabled=readable == 0,
    )

    if typed:
        prompt = typed

    if not prompt:
        return

    history = list(st.session_state.chat_messages)
    st.session_state.chat_messages.append({
        "role": "user",
        "content": prompt,
    })

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.status("در حال جست‌وجوی سند") as status:
            contents = get_document_contents(
                user_id,
                selected_id if mode == "این سند" else None,
            )
            chunks = retrieve_from_documents(
                prompt,
                contents,
                top_k=6 if mode == "همه اسناد" else 5,
            )
            status.update(
                label=f"{len(chunks)} بخش مرتبط پیدا شد",
                state="complete",
            )

        if not chunks:
            answer = "بخش مرتبطی با سؤال شما در سند پیدا نشد."
            st.markdown(answer)
            sources = []
        else:
            answer = st.write_stream(
                stream_answer(prompt, chunks, history)
            )

            if not str(answer).strip():
                answer = "پاسخی از مدل دریافت نشد."
                st.markdown(answer)

            sources = [
                {
                    "label": (
                        f"{source} — بخش {index + 1}"
                        if source
                        else f"بخش {index + 1}"
                    ),
                    "text": text,
                }
                for source, index, text in chunks
            ]
            render_sources(sources)

    st.session_state.chat_messages.append({
        "role": "assistant",
        "content": answer,
        "sources": sources,
    })


def show_settings(user):
    st.markdown(
        '<div class="dm-page-intro"><div class="dm-eyebrow">DOCUMIND / PREFERENCES</div>'
        '<h1>تنظیمات</h1><div class="dm-muted">اطلاعات حساب و پیکربندی فعلی برنامه</div></div>',
        unsafe_allow_html=True,
    )

    with st.container(border=True):
        st.subheader("حساب کاربری")
        st.write(f'نام کاربری: **{user["username"]}**')
        st.caption("اسناد و گفتگوهای شما بر اساس شناسه حساب کاربری تفکیک می‌شوند.")

    with st.container(border=True):
        st.subheader("موتور هوش مصنوعی")
        st.write(f"مدل گفتگو: **{CHAT_MODEL}**")
        st.caption("پاسخ‌گویی با مدل محلی Ollama انجام می‌شود.")
        st.info("برای تغییر مدل یا آدرس سرویس، تنظیمات محیط اجرای برنامه را تغییر دهید.")

    with st.container(border=True):
        st.subheader("حریم خصوصی")
        st.write("فایل‌ها و اطلاعات اسناد در پایگاه داده محلی برنامه نگهداری می‌شوند.")
        st.caption("از پوشه داده‌های برنامه نسخه پشتیبان تهیه کنید و آن را در مخزن عمومی منتشر نکنید.")



def show_engineering_analysis():
    st.title("تحلیل اسناد مهندسی")
    st.caption("استخراج متن و ساختار قابل‌خواندن از نقشه‌های PDF و فایل‌های Excel، به‌همراه بررسی تطبیق متنی اطلاعات.")
    st.info("این بخش نسخه اولیه تحلیل مهندسی است. تشخیص معنای نمادها، بلوک‌های CAD و اعتبارسنجی ابعاد واقعی هنوز انجام نمی‌شود.")
    pdf_file = st.file_uploader("نقشه PDF خروجی AutoCAD", type=["pdf"], key="engineering_pdf")
    excel_file = st.file_uploader("جدول تجهیزات یا مقادیر Excel", type=["xlsx"], key="engineering_xlsx")
    use_ocr = st.checkbox("تلاش برای OCR صفحات تصویری (نیازمند نصب Tesseract و pytesseract)", value=False)
    ocr_language = st.text_input("زبان OCR", value="eng", help="برای مثال eng یا fas+eng")

    if st.button("تحلیل فایل‌ها", type="primary", disabled=not (pdf_file or excel_file)):
        pdf_result = None
        excel_result = None
        if pdf_file:
            try:
                pdf_bytes = pdf_file.getvalue()
                validate_upload(pdf_file.name, pdf_bytes)
                pdf_result = analyze_pdf_drawing(pdf_bytes, ocr=use_ocr, ocr_language=ocr_language.strip() or "eng")
            except Exception as error:
                st.error(f"PDF: {error}")
        if excel_file:
            try:
                excel_bytes = excel_file.getvalue()
                validate_upload(excel_file.name, excel_bytes)
                excel_result = analyze_excel_schedule(excel_bytes)
            except Exception as error:
                st.error(f"Excel: {error}")

        markers = extract_engineering_markers(pdf_result["text"]) if pdf_result else None
        workbook_quality = analyze_workbook_quality(excel_result) if excel_result else None
        marker_comparison = (
            compare_engineering_markers(markers, excel_result)
            if markers and excel_result else None
        )
        report = {
            "pdf": pdf_result,
            "excel": excel_result,
            "comparison": None,
            "engineering_markers": markers,
            "workbook_quality": workbook_quality,
            "marker_comparison": marker_comparison,
        }
        if pdf_result:
            st.subheader("نتیجه نقشه PDF")
            c1, c2, c3 = st.columns(3)
            c1.metric("تعداد صفحات", pdf_result["page_count"])
            c2.metric("اشیای برداری", pdf_result["total_vector_objects"])
            c3.metric("تصاویر تعبیه‌شده", pdf_result["total_embedded_images"])
            if pdf_result["likely_scanned_pages"]:
                st.warning("صفحات احتمالاً اسکن‌شده: " + ", ".join(map(str, pdf_result["likely_scanned_pages"])))
            if pdf_result.get("ocr_error"):
                st.warning(f"OCR اجرا نشد: {pdf_result['ocr_error']}")
            with st.expander("متن استخراج‌شده از نقشه", expanded=True):
                st.text(pdf_result["text"] or "متنی استخراج نشد.")
            with st.expander("جزئیات صفحات"):
                st.dataframe(pdf_result["pages"], use_container_width=True)
            if markers:
                st.subheader("مشخصات و الگوهای متنی شناسایی‌شده")
                st.caption(markers["warning"])
                st.dataframe(markers["items"], use_container_width=True)

        if excel_result:
            st.subheader("نتیجه فایل Excel")
            c1, c2, c3 = st.columns(3)
            c1.metric("تعداد برگه‌ها", excel_result["sheet_count"])
            c2.metric("سلول‌های دارای مقدار", excel_result["total_non_empty_cells"])
            c3.metric("فرمول‌ها", excel_result["total_formulas"])
            for sheet in excel_result["sheets"]:
                with st.expander(f"برگه: {sheet['name']} ({sheet['state']})"):
                    st.caption(f"{sheet['rows']} ردیف · {sheet['columns']} ستون · {sheet['non_empty_cells']} سلول غیرخالی")
                    if sheet["merged_ranges"]:
                        st.write("سلول‌های ادغام‌شده:", ", ".join(sheet["merged_ranges"]))
                    if sheet["formulas"]:
                        st.write("فرمول‌ها:")
                        st.dataframe(sheet["formulas"], use_container_width=True)
                    st.text(sheet["content"] or "محتوای متنی ندارد.")
            if workbook_quality:
                st.subheader("کنترل کیفیت اولیه Excel")
                q1, q2 = st.columns(2)
                q1.metric("شناسه‌های تکراری احتمالی", workbook_quality["duplicate_tag_count"])
                q2.metric("خطاهای ذخیره‌شده فرمول", workbook_quality["formula_error_count"])
                st.caption(workbook_quality["warning"])
                if workbook_quality["duplicate_tags"]:
                    with st.expander("شناسه‌های تکراری"):
                        st.dataframe(
                            [entry for group in workbook_quality["duplicate_tags"] for entry in group],
                            use_container_width=True,
                        )
                if workbook_quality["formula_errors"]:
                    with st.expander("خطاهای فرمول"):
                        st.dataframe(workbook_quality["formula_errors"], use_container_width=True)

        if pdf_result and excel_result:
            comparison = compare_drawing_with_workbook(pdf_result, excel_result)
            report["comparison"] = comparison
            st.subheader("مقایسه نقشه و Excel")
            c1, c2 = st.columns(2)
            c1.metric("مقادیر پیدا‌شده در متن نقشه", comparison["matched_count"])
            c2.metric("مقادیر پیدا‌نشده در متن نقشه", comparison["not_found_count"])
            st.warning(comparison["warning"])
            with st.expander("مقادیر تطبیق‌یافته"):
                st.dataframe(comparison["matched_values"], use_container_width=True)
            with st.expander("مقادیر پیدا‌نشده"):
                st.dataframe(comparison["values_not_found_in_drawing_text"], use_container_width=True)
            if marker_comparison:
                st.subheader("تطبیق مشخصات استخراج‌شده با Excel")
                st.metric("موارد دارای تطبیق", marker_comparison["matched_count"])
                st.caption(marker_comparison["warning"])
                st.dataframe(marker_comparison["items"], use_container_width=True)

        st.download_button("دریافت گزارش تحلیل (JSON)", data=json.dumps(report, ensure_ascii=False, indent=2).encode("utf-8"), file_name="documind-engineering-report.json", mime="application/json")


def show_dashboard():
    user = st.session_state.user
    user_id = user["id"]

    with st.sidebar:
        st.markdown("## DocuMind AI")
        st.caption("دستیار هوشمند اسناد")
        st.divider()
        selected_page = st.radio(
            "بخش‌های برنامه",
            ["اسناد", "گفتگو", "تحلیل مهندسی", "تنظیمات"],
            key="main_navigation",
            label_visibility="collapsed",
        )
        st.divider()
        st.caption(f'حساب فعال: {user["username"]}')
        st.caption(f"مدل: {CHAT_MODEL}")
        st.button("خروج از حساب", on_click=logout, use_container_width=True)

    notice = st.session_state.pop("notice", None)
    warnings = st.session_state.pop("notice_warn", None)

    if notice:
        st.success(notice)

    for warning in warnings or []:
        st.warning(warning)

    if selected_page == "اسناد":
        show_library(user_id)
    elif selected_page == "گفتگو":
        show_chat(user_id)
    elif selected_page == "تحلیل مهندسی":
        show_engineering_analysis()
    else:
        show_settings(user)



if st.session_state.user is None:
    show_auth_page()
else:
    show_dashboard()
