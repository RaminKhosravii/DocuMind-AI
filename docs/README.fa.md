# راهنمای فارسی DocuMind AI

DocuMind AI یک دستیار محلی برای مدیریت اسناد، جست‌وجو در متن فایل‌ها و پرسش‌وپاسخ با کمک مدل هوش مصنوعی است. برنامه با Python و Streamlit ساخته شده و برای اجرای مدل زبانی از Ollama روی همان سیستم استفاده می‌کند.

> **وضعیت پروژه: DEVELOPER MODE (حالت توسعه‌دهنده).** پروژه متن‌باز و آزمایشی است؛ قابلیت‌ها و ساختار آن همچنان در حال توسعه‌اند و هنوز برای استفاده عملیاتی پایدار اعلام نشده است.

## قابلیت‌های فعلی

- افزودن، جست‌وجو، مشاهده، دانلود و حذف اسناد
- استخراج متن از PDF، DOCX، XLSX، PPTX، TXT، MD، CSV، RTF و LOG
- پرسش از یک سند یا مجموعه اسناد حساب کاربری
- بازیابی بخش‌های مرتبط و ارسال آن‌ها به مدل محلی
- ذخیره‌سازی محلی با SQLite
- رمزنگاری محتوای اسناد و فایل‌های اصلی در حالت ذخیره
- رابط راست‌چین با فونت Vazirmatn
- بسته‌بندی دسکتاپ برای ویندوز

## ساختار کلی

- `app.py`: رابط اصلی Streamlit
- `desktop_launcher.py`: اجرای نسخه دسکتاپ ویندوز
- `ai_engine.py`: بازیابی متن، embedding و ارتباط با Ollama
- `database.py`: ذخیره‌سازی SQLite و مدیریت حساب‌ها و اسناد
- `file_processor.py`: استخراج متن فایل‌ها
- `security.py`: اعتبارسنجی فایل‌های ورودی
- `first_run_setup.py`: آماده‌سازی اولیه Ollama و مدل‌ها
- `tests/`: تست‌های خودکار
- `tools/diagnostics/`: ابزارهای بررسی دستی
- `docs/`: مستندات فنی و راهنماها
- `scripts/`: ابزارهای ساخت و امضای ویندوز

ماژول‌های اجرایی اصلی فعلاً در ریشه مخزن باقی مانده‌اند تا مسیر import در Streamlit، پردازش چندفرایندی ویندوز و PyInstaller بدون تغییر ناخواسته حفظ شود.

## پیش‌نیازها

- Python 3.10 یا بالاتر؛ نسخه 3.11 برای CI و ساخت ویندوز استفاده می‌شود.
- Ollama نصب و اجراشده
- فضای دیسک و حافظه کافی برای مدل‌های انتخاب‌شده
- اینترنت برای دریافت اولیه وابستگی‌ها و مدل‌ها

مدل‌های پیش‌فرض فعلی:

```bash
ollama pull qwen3:1.7b
ollama pull nomic-embed-text
```

## اجرای برنامه از سورس

```bash
git clone https://github.com/RaminKhosravii/DocuMind-AI.git
cd DocuMind-AI
python -m venv .venv
```

در PowerShell ویندوز:

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

در لینوکس و macOS:

```bash
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## تست‌ها

```bash
python -m unittest discover -s tests -v
python -m compileall -q .
```

تست‌های خودکار فعلی بخش‌هایی از دیتابیس، جداسازی حساب‌ها، رمزنگاری و اعتبارسنجی فایل را پوشش می‌دهند. تست کامل رابط کاربری، کیفیت پاسخ مدل و نصب واقعی ویندوز هنوز پوشش جامع ندارند.

## ساخت نسخه ویندوز

روی Windows 10/11 نسخه 64 بیتی، Python 3.11 و Inno Setup 6 را نصب کن و سپس اجرا کن:

```bat
build_windows.bat
```

جزئیات در [راهنمای نصب ویندوز](windows-installer.md) آمده است.

## امنیت و حریم خصوصی

- دیتابیس و کلید رمزنگاری باید با هم پشتیبان‌گیری شوند.
- کلید DPAPI ویندوز به حساب کاربری اصلی وابسته است.
- سرویس Ollama باید فقط روی localhost در دسترس باشد.
- رمزنگاری محلی جلوی بدافزار اجراشده با همان حساب ویندوز را نمی‌گیرد.
- فایل دیتابیس، اسناد واقعی، رمزها و کلیدها را در GitHub قرار نده.

## مشارکت

برای گزارش خطا یا ارسال تغییرات، ابتدا [راهنمای مشارکت](../CONTRIBUTING.md) را بخوان. پروژه تحت مجوز MIT منتشر شده است.
