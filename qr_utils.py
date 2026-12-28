"""Make a downloadable QR image containing only the strip serial."""
from io import BytesIO

import qrcode
from PIL import Image, ImageDraw, ImageFont


def qr_image(serial):
    qr = qrcode.make(serial).convert("RGB")
    font = ImageFont.load_default()
    box = font.getbbox(serial)
    label_width = box[2] - box[0]
    label_height = box[3] - box[1]
    image = Image.new("RGB", (qr.width, qr.height + label_height + 20), "white")
    image.paste(qr, (0, 0))
    ImageDraw.Draw(image).text(((qr.width - label_width) // 2, qr.height + 8 - box[1]),
                               serial, font=font, fill="black")
    output = BytesIO()
    image.save(output, format="PNG")
    return output.getvalue()
