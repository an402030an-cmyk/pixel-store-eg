from flask import Flask, render_template, request, send_file, redirect, url_for, flash
import os, io, qrcode
from datetime import datetime
from reportlab.lib.pagesizes import landscape, A4
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader

app = Flask(__name__)
app.secret_key = 'pixel_secret_key'

# path helpers
DESKTOP = os.path.join(os.path.expanduser("~"), "Desktop")

@app.route("/")
def splash():
    return render_template("splash.html")

@app.route("/form", methods=["GET"])
def form():
    return render_template("form.html")

@app.route("/generate", methods=["POST"])
def generate():
    owner = request.form.get("owner","").strip()
    model = request.form.get("model","").strip()
    purchase = request.form.get("purchase","").strip()
    serial = request.form.get("serial","").strip()

    if not (owner and model and purchase and serial):
        flash("جميع الحقول مطلوبة")
        return redirect(url_for('form'))

    # compute expiry date (add 3 months)
    try:
        dt = datetime.fromisoformat(purchase)
    except:
        dt = datetime.now()
    month = dt.month + 3
    year = dt.year + (month-1)//12
    month = ((month-1) % 12) + 1
    day = min(dt.day,28)
    expiry = datetime(year, month, day)

    # create folder on Desktop
    safe_owner = owner.replace("/","-")
    safe_model = model.replace("/","-")
    folder_name = f"{safe_owner} - {safe_model}"
    folder_path = os.path.join(DESKTOP, folder_name)
    os.makedirs(folder_path, exist_ok=True)

    # generate QR image
    qr_data = f"Owner:{owner};Model:{model};Serial:{serial};Expiry:{expiry.date().isoformat()}"
    qr = qrcode.make(qr_data)
    qr_path = os.path.join(folder_path, f"QR_{serial}.png")
    qr.save(qr_path)

    # generate PDF
    pdf_name = f"شهادة الضمان - {model} - {serial}.pdf"
    pdf_path = os.path.join(folder_path, pdf_name)
    c = canvas.Canvas(pdf_path, pagesize=landscape(A4))
    width, height = landscape(A4)

    # background white
    c.setFillColorRGB(1,1,1)
    c.rect(0,0,width,height, fill=1)

    # draw logo at top center
    logo_path = os.path.join(os.getcwd(), 'static', 'images', 'pixel_logo.png')
    try:
        logo = ImageReader(logo_path)
        lw = 160
        c.drawImage(logo, width/2 - lw/2, height - 120, width=lw, preserveAspectRatio=True, mask='auto')
    except Exception as e:
        print("logo error", e)

    # title
    c.setFont("Helvetica-Bold", 24)
    c.setFillColorRGB(0.07,0.2,0.4)
    c.drawCentredString(width/2, height - 150, "شهادة الضمان")

    # details box
    c.setFont("Helvetica", 12)
    x_left = 60
    y = height - 200
    line_height = 20
    c.drawString(x_left, y, f"الموديل: {model}")
    c.drawString(x_left, y - line_height, f"تاريخ الشراء: {purchase}")
    c.drawString(x_left, y - 2*line_height, f"تاريخ انتهاء الضمان: {expiry.date().isoformat()}")
    c.drawString(x_left, y - 3*line_height, f"الرقم التسلسلي: {serial}")

    # terms (right side)
    tx = width - 420
    ty = height - 200
    terms = [
        ("مدة الضمان", "ثلاثة (3) أشهر ضد عيوب الصناعة."),
        ("الاستثناءات", "لا يشمل الضمان أضرار ناتجة عن كسر الشاشة أو سوء الاستخدام."),
        ("ضمان البطارية", "يغطي مدة استخدام تصل إلى ساعتين."),
        ("سياسة الاسترجاع", "يحق استرجاع المنتج خلال 14 يومًا من تاريخ الشراء وفقًا للشروط."),
        ("سياسة الاستبدال", "تتيح الشركة استبدال الجهاز خلال فترة الضمان إذا كان بحالة سليمة.")
    ]
    c.setFont("Helvetica-Bold", 12)
    for i,(t,htext) in enumerate(terms):
        c.drawString(tx, ty - i* (line_height*2), t + ":")
        c.setFont("Helvetica", 11)
        c.drawString(tx + 0, ty - i* (line_height*2) - 14, htext)
        c.setFont("Helvetica-Bold", 12)

    # draw seal at bottom-right
    try:
        seal_path = os.path.join(os.getcwd(), 'static', 'images', 'seal.png')
        seal = ImageReader(seal_path)
        sw = 140
        c.drawImage(seal, width - sw - 40, 40, width=sw, preserveAspectRatio=True, mask='auto')
    except Exception as e:
        print("seal error", e)

    # draw QR in bottom-left
    try:
        qr_img = ImageReader(qr_path)
        qw = 120
        c.drawImage(qr_img, 40, 40, width=qw, preserveAspectRatio=True, mask='auto')
    except Exception as e:
        print("qr error", e)

    c.showPage()
    c.save()

    return render_template("done.html", folder=folder_path, pdf=os.path.basename(pdf_path), qr=os.path.basename(qr_path))

if __name__ == '__main__':
    app.run(debug=True)
