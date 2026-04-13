import requests
from PIL import Image
import io
import time
import urllib.parse

def generate_image(prompt: str, retries: int = 2) -> Image.Image | None:
    """
    توليد صورة باستخدام Pollinations.AI (نموذج flux).
    مجاني تمامًا، لا يحتاج مفتاح.
    """
    for attempt in range(retries):
        try:
            encoded_prompt = urllib.parse.quote(prompt)
            url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?model=flux&width=1024&height=1024&nologo=true"
            
            response = requests.get(url, timeout=60)
            response.raise_for_status()
            
            image = Image.open(io.BytesIO(response.content))
            time.sleep(2)  # ننتظر قليلاً احترامًا للخدمة المجانية
            print("✅ تم إنشاء الصورة باستخدام Pollinations.AI")
            return image
        except Exception as e:
            print(f"⚠️ محاولة {attempt+1} فشلت: {e}")
            time.sleep(3)
    print("❌ فشل إنشاء الصورة بعد عدة محاولات.")
    return None