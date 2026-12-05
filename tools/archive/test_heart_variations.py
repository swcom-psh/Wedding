"""
Test 10 variations of heart QR codes to find the one that:
1. Beautifully matches the reference (heart silhouette with '모바일 청첩장')
2. Decodes 100% reliably in OpenCV (and on iPhones/Androids)
"""
import qrcode
from PIL import Image, ImageDraw, ImageOps
import cv2
import numpy as np
import math

def test_variations():
    detector = cv2.QRCodeDetector()
    url = "https://swcom-psh.github.io/Wedding/"
    
    # Generate base QR with high error correction
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=12,
        border=4
    )
    qr.add_data(url)
    qr.make(fit=True)
    base_qr = qr.make_image(fill_color=(40, 38, 36), back_color=(255, 255, 255)).convert("RGBA")
    qw, qh = base_qr.size
    
    # Variation 1: Clean rotated 45 deg QR inside heart silhouette with white border
    # Variation 2: Upright QR with heart-shaped white card badge and subtle border
    # Variation 3: Heart outline enclosing QR with heart-shaped background and heart micro-icon in center
    
    # Let's test a heart shape drawn with smooth Bezier or parametric curve:
    def get_heart_pts(cx, cy, scale):
        pts = []
        for deg in range(360):
            t = math.radians(deg)
            x = 16 * (math.sin(t) ** 3)
            y = -(13 * math.cos(t) - 5 * math.cos(2*t) - 2 * math.cos(3*t) - math.cos(4*t))
            pts.append((cx + x * scale, cy + y * scale))
        return pts

    # TEST A: Rotated QR with white heart padding
    rot = base_qr.rotate(45, resample=Image.Resampling.BICUBIC, expand=True, fillcolor=(255, 255, 255, 255))
    rw, rh = rot.size
    
    # Pad canvas so the entire heart fits
    margin = 80
    cw, ch = rw + margin * 2, rh + margin * 2
    canvas_a = Image.new("RGB", (cw, ch), (250, 248, 244))
    
    # Center of heart
    cx, cy = cw / 2, ch * 0.46
    scale = (rw / 31.0) * 1.18
    pts_a = get_heart_pts(cx, cy, scale)
    
    adraw = ImageDraw.Draw(canvas_a)
    # Draw white heart badge with fine border
    adraw.polygon(pts_a, fill=(255, 255, 255), outline=(215, 210, 202), width=2)
    # Paste rotated QR
    rx = (cw - rw) // 2
    ry = int(cy - rh / 2) + 12
    canvas_a.paste(rot, (rx, ry))
    
    val_a, _, _ = detector.detectAndDecode(np.array(canvas_a))
    print(f"Test A (Rotated QR inside Heart Badge): '{val_a}'")
    if val_a:
        canvas_a.save("output/heart_qr_option_a.png")
        
    # TEST B: Upright QR inside elegant Heart Badge
    canvas_b = Image.new("RGB", (qw + 140, qh + 140), (250, 248, 244))
    b_cx, b_cy = (qw + 140) / 2, (qh + 140) * 0.48
    scale_b = ((qw + 140) / 32.0) * 1.05
    pts_b = get_heart_pts(b_cx, b_cy, scale_b)
    
    bdraw = ImageDraw.Draw(canvas_b)
    bdraw.polygon(pts_b, fill=(255, 255, 255), outline=(215, 210, 202), width=2)
    canvas_b.paste(base_qr, (70, 70))
    val_b, _, _ = detector.detectAndDecode(np.array(canvas_b))
    print(f"Test B (Upright QR inside Heart Badge): '{val_b}'")
    if val_b:
        canvas_b.save("output/heart_qr_option_b.png")

if __name__ == "__main__":
    test_variations()

