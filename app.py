import base64
import io
import os

from flask import Flask, render_template, request
from PIL import Image, ImageDraw, ImageFont, ImageOps

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024  # 10 MB

FONT_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
ALLOWED = {"png", "jpg", "jpeg", "gif", "webp", "bmp"}


def load_font(size):
    try:
        return ImageFont.truetype(FONT_PATH, size)
    except OSError:
        return ImageFont.load_default(size=size)


def wrap_text(draw, text, font, max_width, stroke):
    lines = []
    current = ""
    for word in text.split():
        test = (current + " " + word).strip()
        width = draw.textbbox((0, 0), test, font=font, stroke_width=stroke)[2]
        if width <= max_width or not current:
            current = test
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def layout_text(draw, text, img_w, img_h):
    text = text.upper().strip()
    if not text:
        return None
    max_w = int(img_w * 0.95)
    max_h = int(img_h * 0.30)
    size = max(img_h // 8, 14)
    while size >= 12:
        font = load_font(size)
        stroke = max(2, size // 12)
        lines = wrap_text(draw, text, font, max_w, stroke)
        line_h = draw.textbbox((0, 0), "Ag", font=font, stroke_width=stroke)[3]
        total_h = line_h * len(lines) + 4 * (len(lines) - 1)
        widest = max(
            draw.textbbox((0, 0), l, font=font, stroke_width=stroke)[2] for l in lines
        )
        if total_h <= max_h and widest <= max_w:
            break
        size -= 2
    return font, stroke, lines, line_h, total_h


def draw_block(draw, text, img_w, img_h, position):
    result = layout_text(draw, text, img_w, img_h)
    if result is None:
        return
    font, stroke, lines, line_h, total_h = result
    margin = 10
    y = margin if position == "top" else img_h - total_h - margin - stroke
    for line in lines:
        w = draw.textbbox((0, 0), line, font=font, stroke_width=stroke)[2]
        x = (img_w - w) / 2
        draw.text(
            (x, y),
            line,
            font=font,
            fill="white",
            stroke_width=stroke,
            stroke_fill="black",
        )
        y += line_h + 4


def make_meme(file_stream, top, bottom):
    img = Image.open(file_stream)
    img = ImageOps.exif_transpose(img).convert("RGB")
    img.thumbnail((1200, 1200))
    draw = ImageDraw.Draw(img)
    w, h = img.size
    draw_block(draw, top, w, h, "top")
    draw_block(draw, bottom, w, h, "bottom")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return base64.b64encode(buf.getvalue()).decode("ascii")


@app.route("/", methods=["GET", "POST"])
def index():
    meme = None
    error = None
    top = ""
    bottom = ""
    if request.method == "POST":
        file = request.files.get("image")
        top = request.form.get("top_text", "")
        bottom = request.form.get("bottom_text", "")
        if not file or file.filename == "":
            error = "Izberi sliko."
        elif file.filename.rsplit(".", 1)[-1].lower() not in ALLOWED:
            error = "Nepodprt format slike."
        else:
            try:
                meme = make_meme(file.stream, top, bottom)
            except Exception:
                error = "Slike ni bilo mogoce obdelati."
    return render_template("index.html", meme=meme, error=error, top=top, bottom=bottom)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)