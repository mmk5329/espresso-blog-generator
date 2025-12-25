import os
import requests
from bs4 import BeautifulSoup
from openai import OpenAI
from tavily import TavilyClient
from docx import Document
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from dotenv import load_dotenv
import logging
import random

load_dotenv()

# تنظیمات
XAI_API_KEY = os.getenv("XAI_API_KEY")
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
EMAIL_USER = os.getenv("EMAIL_USER")
EMAIL_PASS = os.getenv("EMAIL_PASS")
RECIPIENT_EMAIL = os.getenv("RECIPIENT_EMAIL")

logging.basicConfig(level=logging.INFO)

# کلاینت‌ها
grok_client = OpenAI(api_key=XAI_API_KEY, base_url="https://api.x.ai/v1")
tavily_client = TavilyClient(api_key=TAVILY_API_KEY)

# لیست محصولات از سند شما (یا اسکریپ کنید)
products = [
    "آداپتور قیف آسیاب مازر (Mazzer) | سایز 57-60mm (جنس ABS)",
    "آسیاب قهوه فیورنتزاتو (Fiorenzato) مدل F64 Evo | تیغه 64mm فن‌دار",
    "اتصال جوشی اوژ (Ogive) 12mm | مهره 1/2 اینچ (برنج کم‌سرب CW510L)",
    # ... بقیه محصولات را اضافه کنید
    "المنت سیمونلی (Simonelli) 2 گروپ 3000 وات | طول 340mm (CW509L)"
]

def fetch_product_research(product_name):
    query = f"مشخصات فنی و نکات کاربردی {product_name} برای دستگاه های اسپرسو"
    try:
        response = tavily_client.search(query=query, max_results=5)
        research = "\n".join([result['content'] for result in response['results']])
        return research
    except Exception as e:
        logging.error(f"Tavily error: {e}")
        return ""

def generate_content(product_name):
    research = fetch_product_research(product_name)
    prompt = f"""
    یک پست بلاگ SEO-friendly به زبان فارسی بنویس برای محصول: {product_name}
    محتوا باید علمی، عملی و جذاب باشد. شامل:
    - معرفی محصول و کاربردش در دستگاه‌های اسپرسو
    - مشخصات فنی
    - مزایا و نکات نصب/استفاده
    - چرا این محصول ضروری است
    از این اطلاعات تحقیقاتی استفاده کن:
    {research}
    طول پست حدود 800-1000 کلمه، با تیترهای H2 و لیست.
    """
    try:
        response = grok_client.chat.completions.create(
            model="grok-4",  # یا grok-beta اگر دسترسی دارید
            messages=[{"role": "user", "content": prompt}],
            temperature=0.8
        )
        return response.choices[0].message.content
    except Exception as e:
        logging.error(f"Grok error: {e}")
        return "خطا در تولید محتوا"

def save_to_word(content, product_name):
    doc = Document()
    doc.add_heading(f'پست بلاگ: {product_name}', 0)
    doc.add_paragraph(content)
    safe_name = "".join(c for c in product_name if c.isalnum() or c in (' ', '_')).rstrip()
    file_name = f"{safe_name[:50]}.docx"
    doc.save(file_name)
    return file_name

def send_email(file_name, product_name):
    # همان کد قبلی، اما با try/except
    try:
        # ... کد ارسال ایمیل
        logging.info("ایمیل ارسال شد")
    except Exception as e:
        logging.error(f"Email error: {e}")

def main():
    # انتخاب random یا همه
    selected_products = random.sample(products, min(3, len(products)))  # مثلاً 3 تا
    for product in selected_products:
        logging.info(f"پردازش: {product}")
        content = generate_content(product)
        file_name = save_to_word(content, product)
        send_email(file_name, product)
        os.remove(file_name)  # پاک کردن فایل بعد ارسال

if __name__ == "__main__":
    main()
