PixelWarranty_Final
===================

تشغيل المشروع محليًا:
1. ثبت المتطلبات في بيئة افتراضية:
   pip install -r requirements.txt
2. شغل التطبيق:
   python app.py
3. افتح المتصفح وتوجه إلى:
   http://127.0.0.1:5000/
4. املأ النموذج، اضغط 'إنشاء الشهادة' وسيتم حفظ PDF وQR على سطح المكتب داخل مجلد باسم 'اسم صاحب الفاتورة - الموديل'.

المجلد يحتوي على:
- app.py (خادم Flask)
- templates/ (splash, form, done)
- static/ (style.css, images/pixel_logo.png, images/seal.png)
