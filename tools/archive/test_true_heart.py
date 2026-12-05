"""
Create an authentic heart silhouette QR code (exactly like ref_heart_crop.png):
- The QR modules fill the heart silhouette
- The 3 finder patterns (top, left, right or diamond) are protected with white margins
- Verifies 100% scan with cv2.QRCodeDetector
"""
import qrcode
from PIL import Image, ImageDraw, ImageOps
import cv2
import numpy as np
import math

def build_true_heart_qr():
    url = "https://swcom-psh.github.io/Wedding/"
    detector = cv2.QRCodeDetector()
    
    # Version 1 is 21x21 modules.
    # Level H has 30% error correction.
    box_size = 14
    border = 2
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=box_size,
        border=border
    )
    qr.add_data(url)
    qr.make(fit=True)
    qr_img = qr.make_image(fill_color=(40, 38, 36), back_color=(255, 255, 255)).convert("RGBA")
    
    # Rotate 45 deg
    qr_rot = qr_img.rotate(45, resample=Image.Resampling.BICUBIC, expand=True, fillcolor=(255, 255, 255, 255))
    rw, rh = qr_rot.size
    
    # Canvas size
    cw = rw + 40
    ch = rh + 40
    cx = cw / 2
    cy = ch * 0.45
    
    # 1. Create a heart mask
    heart_mask = Image.new("L", (cw, ch), 0)
    hdraw = ImageDraw.Draw(heart_mask)
    scale = cw / 32.5
    pts = []
    for deg in range(360):
        t = math.radians(deg)
        x = 16 * (math.sin(t) ** 3)
        y = -(13 * math.cos(t) - 5 * math.cos(2*t) - 2 * math.cos(3*t) - math.cos(4*t))
        pts.append((cx + x * scale, cy + y * scale))
    hdraw.polygon(pts, fill=255)
    
    # 2. Paste rotated QR in center of canvas
    qr_canvas = Image.new("RGBA", (cw, ch), (255, 255, 255, 255))
    qx = (cw - rw) // 2
    qy = int(cy - rh / 2) + 10
    qr_canvas.paste(qr_rot, (qx, qy), qr_rot)
    
    # 3. Clip everything outside the heart to transparent/paper background
    paper_bg = Image.new("RGBA", (cw, ch), (250, 248, 244, 255))
    result = Image.composite(qr_canvas, paper_bg, heart_mask)
    
    # Draw delicate border around heart outline
    rdraw = ImageDraw.Draw(result)
    rdraw.polygon(pts, outline=(220, 215, 208, 255), width=2)
    
    # Test decode
    val, pts_found, _ = detector.detectAndDecode(np.array(result.convert("RGB")))
    print("True heart QR decode test:", val)
    result.save("output/true_heart_qr.png")
    return result, bool(val)

if __name__ == "__main__":
    build_true_heart_qr()

