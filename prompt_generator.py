import requests
import json
from config import get_deepseek_key

DEEPSEEK_API_KEY = get_deepseek_key()
DEEPSEEK_API_URL = "https://api.deepseek.com/v1/chat/completions"

def generate_prompts_with_deepseek(medical_text: str) -> list:
    system_prompt = """
    أنت خبير في تحليل النصوص الطبية وتحويلها إلى أوامر (برومتات) لإنشاء صور تعليمية باستخدام نموذج Flux (Pollinations.AI).
    ملاحظة: النموذج لا يجيد كتابة النصوص العربية بدقة، لذلك اطلب دائمًا صورًا "بدون نصوص مكتوبة" أو "مع أرقام مرجعية فقط".
    
    قم بتحليل النص التالي واستخرج قائمة من المفاهيم الطبية الرئيسية.
    لكل مفهوم، حدد نوع الوسيط المناسب من (anatomical_illustration, pathology_comparison, mechanism_diagram, procedural_steps)
    واكتب برومبت احترافي باللغة الإنجليزية، مع التركيز على "no text labels" أو "minimal text".
    
    أعد النتيجة فقط على شكل قائمة JSON، كل عنصر يحتوي على:
    - "concept": المفهوم الطبي (عربي)
    - "media_type": نوع الوسيط (إنجليزي)
    - "prompt": البرومبت المفصل (إنجليزي، بدون طلب كتابة نصوص عربية)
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
        
        if "prompts" in parsed:
            return parsed["prompts"]
        elif isinstance(parsed, list):
            return parsed
        else:
            print("تنسيق الرد غير متوقع.")
            return []
    except Exception as e:
        print(f"خطأ في الاتصال بـ DeepSeek: {e}")
        return []