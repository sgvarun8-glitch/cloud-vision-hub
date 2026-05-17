from flask import Flask, render_template, request, redirect, url_for, send_file
import os
from PIL import Image, ImageFilter, ImageOps
import pytesseract
from datetime import datetime

app = Flask(__name__)

# 🔧 Set your Tesseract path
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

UPLOAD_FOLDER = 'static/uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

history = []

# ---------------- LOGIN ---------------- #
@app.route('/')
def start():
    return render_template('login.html')

@app.route('/login', methods=['POST'])
def login():
    cloud_id = request.form.get('cloud_id')
    access_key = request.form.get('access_key')

    if cloud_id == "cloud_admin" and access_key == "cloud123":
        return redirect(url_for('home'))
    else:
        return render_template('login.html', error="Invalid Cloud Credentials ❌")

# ---------------- HOME ---------------- #
@app.route('/home')
def home():
    return render_template('index.html', history=history)

# ---------------- UPLOAD ---------------- #
@app.route('/upload', methods=['POST'])
def upload():
    file = request.files.get('image')

    if file and file.filename != "":
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
        file.save(filepath)

        size = os.path.getsize(filepath) // 1024

        try:
            img = Image.open(filepath)

            img = ImageOps.grayscale(img)
            img = ImageOps.autocontrast(img)
            img = img.filter(ImageFilter.SHARPEN)

            text = pytesseract.image_to_string(img)

            if text.strip():
                status = "Text extraction successful"
            else:
                status = "No text found"

        except:
            text = ""
            status = "Text extraction failed"

        # 🔍 TEXT ANALYSIS
        words = text.split()
        word_count = len(words)
        keywords = list(set(words))[:5]

        # 🤖 SIMPLE DETECTION
        filename = file.filename.lower()

        if text.strip():
            obj = "Document"
        elif "dog" in filename or "cat" in filename:
            obj = "Animal"
        elif "car" in filename or "bike" in filename:
            obj = "Vehicle"
        else:
            obj = "Unknown"

        # 🕓 HISTORY WITH TIME
        history.append({
            'filename': file.filename,
            'text': text,
            'size': size,
            'status': status,
            'type': obj,
            'word_count': word_count,
            'time': datetime.now().strftime("%d %b %Y, %I:%M %p")
        })

        return render_template(
            'index.html',
            history=history,
            image=file.filename,
            extracted_text=text,
            status=status,
            size=size,
            type=obj,
            word_count=word_count,
            keywords=keywords
        )

    return redirect(url_for('home'))

# ---------------- DOWNLOAD ---------------- #
@app.route('/download')
def download():
    if history:
        with open("output.txt", "w") as f:
            f.write(history[-1]['text'])
        return send_file("output.txt", as_attachment=True)
    return "No data"

# ---------------- END PAGE ---------------- #
@app.route('/end')
def end():
    return render_template('end.html')

# ---------------- RUN ---------------- #
if __name__ == '__main__':
    app.run(debug=True)