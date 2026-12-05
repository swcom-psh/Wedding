import qrcode
from PIL import Image, ImageDraw
import cv2
import numpy as np
import random

url = 'https://swcom-psh.github.io/Wedding/'
detector = cv2.QRCodeDetector()

for qz_mod in [0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 4.0]:
    qr = qrcode.QRCode(
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=8,
        border=0
    )
    qr.add_data(url)
    qr.make(fit=True)
    qr_img = qr.make_image(fill_color=(42, 40, 38), back_color=(255, 255, 255)).convert('RGBA')
    qw, qh = qr_img.size
    
    qz_px = int(8 * qz_mod)
    canvas_w = qw + 160
    canvas = Image.new('RGB', (canvas_w, canvas_w), (255, 255, 255))
    draw = ImageDraw.Draw(canvas)
    
    # Fill background with dummy QR modules
    random.seed(42)
    for y in range(0, canvas_w, 8):
        for x in range(0, canvas_w, 8):
            if random.random() < 0.5:
                draw.rectangle((x, y, x + 7, y + 7), fill=(42, 40, 38))
                
    core_x = (canvas_w - qw) // 2
    core_y = (canvas_w - qh) // 2
    
    # White quiet zone
    draw.rectangle((core_x - qz_px, core_y - qz_px, core_x + qw + qz_px - 1, core_y + qh + qz_px - 1), fill=(255, 255, 255))
    canvas.paste(qr_img, (core_x, core_y))
    
    val, pts, _ = detector.detectAndDecode(np.array(canvas))
    print(f'Quiet zone {qz_mod} modules ({qz_px}px): Decoded = "{val}"')
    if val:
        canvas.save(f'output/test_qz_{qz_mod}.png')

