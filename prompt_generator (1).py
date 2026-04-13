import requests
import json
from config import get_deepseek_key

DEEPSEEK_API_KEY = get_deepseek_key()
DEEPSEEK_API_URL = "https://api.deepseek.com/v1/chat/completions"

def generate_prompts_with_deepseek(medical_text: str) -> list:
    """
    إرسال النص الطبي إلى DeepSeek API.
    DeepSeek يحلل النص ويخرج قائمة من البرومتات (أوامر توليد الصور) بصيغة JSON.
    """
    system_prompt = """
    أنت خبير في تحليل النصوص الطبية وتحويلها إلى أوامر (برومتات) لإنشاء صور تعليمية باستخدام نموذج Flux (Pollinations.AI).
    ملاحظة مهمة: النموذج المستهدف لا يجيد كتابة النصوص العربية بدقة داخل الصورة.
    لذلك، اطلب دائمًا صورًا "بدون نصوص مكتوبة" (no text labels) أو "مع أرقام مرجعية فقط".
    
    قم بتحليل النص التالي واستخرج قائمة من المفاهيم الطبية الرئيسية.
    لكل مفهوم، حدد نوع الوسيط المناسب من: anatomical_illustration, pathology_comparison, mechanism_diagram, procedural_steps
    واكتب برومبت احترافي باللغة الإنجليزية، مع التركيز على "clean, no text, unlabeled, white background".
    
    أعد النتيجة فقط على شكل قائمة JSON، كل عنصر يحتوي على:
    - "concept": المفهوم الطبي (نص عربي)
    - "media_type": نوع الوسيط (نص إنجليزي)
    - "prompt": البرومبت المفصل (نص إنجليزي، بدون طلب كتابة عربية)
    """
    
    headers = {
        "Authorization": f"Bearer {DEEPSEEK_API_KEY}",
        "Content-Type": "application/json"
    }
    
    data = {
        "model": "deepseek-chat",
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": medical_text}
        ],
        "response_format": {"type": "json_object"}
    }
    
    try:
        response = requests.post(DEEPSEEK_API_URL, headers=headers, json=data)
        response.raise_for_status()
        result = response.json()
        content = result["choices"][0]["message"]["content"]
        parsed = json.loads(content)
        
        # التعامل مع تنسيقات JSON المحتملة
        if "prompts" in parsed:
            return parsed["prompts"]
        elif isinstance(parsed, list):
            return parsed
        else:
            print("تنسيق الرد من DeepSeek غير متوقع.")
            return []
    except Exception as e:
        print(f"خطأ في الاتصال بـ DeepSeek: {e}")
        return []