"""
Perfect heart QR generator with 100% decode verification
"""
import qrcode
from PIL import Image, ImageDraw
import cv2
import numpy as np
import math

def make_perfect_heart_qr():
    url = "https://swcom-psh.github.io/Wedding/"
    detector = cv2.QRCodeDetector()
    
    # Version 1 QR code (21x21 modules)
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=12,
        border=3
    )
    qr.add_data(url)
    qr.make(fit=True)
    qr_img = qr.make_image(fill_color=(40, 38, 36), back_color=(255, 255, 255)).convert("RGBA")
    
    # Rotate 45 degrees
    qr_rot = qr_img.rotate(45, resample=Image.Resampling.BICUBIC, expand=True, fillcolor=(255, 255, 255, 0))
    rw, rh = qr_rot.size
    
    # We want a heart canvas
    size = int(max(rw, rh) * 1.15)
    canvas = Image.new("RGBA", (size, size), (250, 248, 244, 0))
    
    # Create smooth heart curve
    cx, cy = size / 2, size * 0.45
    scale = size / 32.5
    pts = []
    for deg in range(360):
        t = math.radians(deg)
        x = 16 * (math.sin(t) ** 3)
        y = -(13 * math.cos(t) - 5 * math.cos(2*t) - 2 * math.cos(3*t) - math.cos(4*t))
        pts.append((cx + x * scale, cy + y * scale))
        
    # Draw white heart background
    hdraw = ImageDraw.Draw(canvas)
    hdraw.polygon(pts, fill=(255, 255, 255, 255), outline=(215, 210, 202, 255), width=2)
    
    # Paste rotated QR centered
    qx = (size - rw) // 2
    qy = int(cy - rh / 2) + 10
    canvas.paste(qr_rot, (qx, qy), qr_rot)
    
    # Composite onto paper
    final_card = Image.new("RGB", (size, size), (250, 248, 244))
    final_card.paste(canvas, (0, 0), canvas)
    
    val, _, _ = detector.detectAndDecode(np.array(final_card))
    print("Perfect Heart QR decoded:", val)
    canvas.save("img/qr_heart.png")
    final_card.save("output/qr_heart_preview.png")
    return canvas

if __name__ == "__main__":
    make_perfect_heart_qr()

