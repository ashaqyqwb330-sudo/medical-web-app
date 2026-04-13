import tkinter as tk
from tkinter import filedialog, scrolledtext, messagebox
import threading
import os
import zipfile
import json
from datetime import datetime
from text_extractor import extract_text_from_pdf
from prompt_generator import generate_prompts_with_deepseek
from image_generator import generate_image

class MedicalPromptApp:
    def __init__(self, root):
        self.root = root
        self.root.title("مولد الصور الطبية - الإصدار النهائي")
        self.root.geometry("800x650")
        self.medical_text = ""
        self.create_widgets()
    
    def create_widgets(self):
        # زر رفع الملف
        self.upload_btn = tk.Button(self.root, text="📁 رفع ملف PDF", command=self.load_file, bg="#4CAF50", fg="white", font=("Arial", 12))
        self.upload_btn.pack(pady=10)
        
        # منطقة عرض النص المستخرج
        self.text_area = scrolledtext.ScrolledText(self.root, height=12, width=90, wrap=tk.WORD, font=("Arial", 10))
        self.text_area.pack(pady=10, padx=10)
        
        # زر بدء المعالجة
        self.start_btn = tk.Button(self.root, text="🚀 بدء التحليل وإنشاء الصور", command=self.start_processing, state=tk.DISABLED, bg="#2196F3", fg="white", font=("Arial", 12))
        self.start_btn.pack(pady=10)
        
        # شريط الحالة
        self.progress_label = tk.Label(self.root, text="", font=("Arial", 10), fg="blue")
        self.progress_label.pack()
        
        # منطقة عرض النتائج والتفاصيل
        self.result_area = scrolledtext.ScrolledText(self.root, height=12, width=90, wrap=tk.WORD, font=("Arial", 10))
        self.result_area.pack(pady=10, padx=10)
    
    def load_file(self):
        file_path = filedialog.askopenfilename(filetypes=[("PDF files", "*.pdf")])
        if file_path:
            self.progress_label.config(text="⏳ جاري استخراج النص من PDF...")
            self.medical_text = extract_text_from_pdf(file_path)
            if self.medical_text:
                self.text_area.delete(1.0, tk.END)
                # عرض أول 1500 حرف فقط لتجنب التباطؤ
                self.text_area.insert(tk.END, self.medical_text[:1500] + ("..." if len(self.medical_text) > 1500 else ""))
                self.start_btn.config(state=tk.NORMAL)
                self.progress_label.config(text="✅ تم استخراج النص. يمكنك البدء.")
            else:
                messagebox.showerror("خطأ", "لم يتم استخراج أي نص من ملف PDF.")
                self.progress_label.config(text="")
    
    def start_processing(self):
        if not self.medical_text:
            messagebox.showerror("خطأ", "الرجاء رفع ملف PDF أولاً.")
            return
        
        # تعطيل الأزرار أثناء المعالجة
        self.start_btn.config(state=tk.DISABLED)
        self.upload_btn.config(state=tk.DISABLED)
        self.result_area.delete(1.0, tk.END)
        self.result_area.insert(tk.END, "⏳ جاري معالجة الطلب... قد يستغرق هذا وقتًا حسب عدد الصور.\n")
        
        # تشغيل المعالجة في خيط منفصل حتى لا تتجمد الواجهة
        thread = threading.Thread(target=self.process_data)
        thread.start()
    
    def process_data(self):
        try:
            self.update_ui("📝 الخطوة 1/3: تحليل النص وإنشاء البرومتات (باستخدام DeepSeek)...")
            prompts_data = generate_prompts_with_deepseek(self.medical_text)
            
            if not prompts_data:
                self.update_ui("❌ فشل تحليل النص. تأكد من مفتاح DeepSeek API ومن اتصال الإنترنت.")
                return
            
            self.update_ui(f"✅ تم إنشاء {len(prompts_data)} برومبت. بدء إنشاء الصور...")
            
            # إنشاء مجلد مؤقت للصور
            output_dir = f"output_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            os.makedirs(output_dir, exist_ok=True)
            images_info = []
            
            for i, item in enumerate(prompts_data):
                self.update_ui(f"🎨 الخطوة 2/3: إنشاء الصورة {i+1}/{len(prompts_data)}: {item['concept']}")
                image = generate_image(item['prompt'])
                
                if image:
                    # اسم الملف: رقم + نوع الوسيط + .png
                    safe_filename = f"{i+1:03d}_{item['media_type']}.png"
                    image_path = os.path.join(output_dir, safe_filename)
                    image.save(image_path, "PNG")
                    images_info.append({
                        "filename": safe_filename,
                        "concept": item['concept'],
                        "media_type": item['media_type'],
                        "prompt": item['prompt']
                    })
            
            self.update_ui("📦 الخطوة 3/3: حفظ البيانات وإنشاء ملف النتائج...")
            # حفظ تقرير JSON
            report_path = os.path.join(output_dir, "report.json")
            with open(report_path, "w", encoding="utf-8") as f:
                json.dump(images_info, f, indent=2, ensure_ascii=False)
            
            # إنشاء ملف ZIP
            zip_filename = f"medical_images_{datetime.now().strftime('%Y%m%d_%H%M%S')}.zip"
            with zipfile.ZipFile(zip_filename, 'w') as zipf:
                for root, dirs, files in os.walk(output_dir):
                    for file in files:
                        zipf.write(os.path.join(root, file), arcname=os.path.relpath(os.path.join(root, file), output_dir))
            
            self.update_ui(f"\n✅ تم الانتهاء بنجاح! تم إنشاء {len(images_info)} صورة.")
            self.update_ui(f"📥 ملف النتائج: {zip_filename} (موجود في نفس مجلد التطبيق)")
            
            # حذف المجلد المؤقت
            import shutil
            shutil.rmtree(output_dir)
            
        except Exception as e:
            self.update_ui(f"❌ خطأ غير متوقع: {str(e)}")
        finally:
            self.root.after(0, self.enable_buttons)
    
    def update_ui(self, message):
        """تحديث واجهة المستخدم من داخل الخيط (آمن)"""
        self.root.after(0, lambda: self.result_area.insert(tk.END, message + "\n"))
        self.root.after(0, lambda: self.result_area.see(tk.END))
        self.root.after(0, lambda: self.progress_label.config(text=message))
    
    def enable_buttons(self):
        self.start_btn.config(state=tk.NORMAL)
        self.upload_btn.config(state=tk.NORMAL)
        self.progress_label.config(text="جاهز")

if __name__ == "__main__":
    root = tk.Tk()
    app = MedicalPromptApp(root)
    root.mainloop()