from flask import Flask, render_template, request, send_file
import os
import uuid
from parser import extract_fcu_data

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
OUTPUT_FOLDER = "outputs"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/upload", methods=["POST"])
def upload_file():
    file = request.files["pdf"]

    if file:
        pdf_path = os.path.join(UPLOAD_FOLDER, file.filename)
        file.save(pdf_path)

        df = extract_fcu_data(pdf_path)

        filename = f"FCU_Summary_{uuid.uuid4().hex[:6]}.xlsx"
        output_path = os.path.join(OUTPUT_FOLDER, filename)

        df.to_excel(output_path, index=False)

        return send_file(output_path, as_attachment=True)

    return "Upload failed"

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
