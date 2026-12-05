"""
Test heart QR styles:
Style 1: Heart-shaped badge with subtle border and crisp scannable QR inside
Style 2: Heart-shaped QR code with custom heart mask that leaves quiet zones intact
Style 3: Micro-heart modules or heart-shaped center
"""
import qrcode
from PIL import Image, ImageDraw, ImageOps
import cv2
import numpy as np
import math

def test_heart_styles():
    url = "https://swcom-psh.github.io/Wedding/"
    detector = cv2.QRCodeDetector()
    
    # Generate high quality QR
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=12,
        border=2
    )
    qr.add_data(url)
    qr.make(fit=True)
    qr_img = qr.make_image(fill_color=(40, 38, 36), back_color=(255, 255, 255)).convert("RGBA")
    
    # Rotated 45 degrees
    qr_rot = qr_img.rotate(45, resample=Image.Resampling.BICUBIC, expand=True, fillcolor=(255, 255, 255, 255))
    rw, rh = qr_rot.size
    
    # Style 1: Heart silhouette containing the rotated QR code
    # We want a heart that snugly fits the rotated QR code
    pad = 20
    cw, ch = rw + pad * 2, rh + pad * 2
    heart_badge = Image.new("RGBA", (cw, ch), (250, 248, 244, 0))
    hdraw = ImageDraw.Draw(heart_badge)
    
    # Parametric heart that encompasses the rotated diamond
    cx, cy = cw / 2, ch * 0.46
    s = (cw / 33.0) * 1.08
    pts = []
    for deg in range(360):
        t = math.radians(deg)
        x = 16 * (math.sin(t) ** 3)
        y = -(13 * math.cos(t) - 5 * math.cos(2*t) - 2 * math.cos(3*t) - math.cos(4*t))
        pts.append((cx + x * s, cy + y * s))
        
    # Draw white/cream heart base with delicate border
    hdraw.polygon(pts, fill=(255, 255, 255, 255), outline=(210, 205, 198, 255), width=2)
    
    # Paste rotated QR centered inside heart
    qx = (cw - rw) // 2
    qy = int(cy - rh / 2) + 12
    heart_badge.paste(qr_rot, (qx, qy), qr_rot)
    
    # Test decode of Style 1
    # Composite onto paper
    paper = Image.new("RGB", (cw, ch), (250, 248, 244))
    paper.paste(heart_badge, (0, 0), heart_badge)
    paper.save("output/heart_qr_style1.png")
    
    val1, _, _ = detector.detectAndDecode(np.array(paper))
    print("Style 1 (Heart badge + Rotated QR):", val1)
    
    # Style 2: Cutout heart where the QR itself is clipped by the heart mask, but a 4px white margin is added inside the heart
    # Let's test if an upright QR code inside a heart mask with white border decodes:
    uw, uh = qr_img.size
    h_canvas = Image.new("RGBA", (uw + 60, uh + 60), (250, 248, 244, 0))
    h_draw2 = ImageDraw.Draw(h_canvas)
    cx2, cy2 = (uw + 60) / 2, (uh + 60) * 0.48
    s2 = ((uw + 60) / 33.0) * 1.15
    pts2 = []
    for deg in range(360):
        t = math.radians(deg)
        x = 16 * (math.sin(t) ** 3)
        y = -(13 * math.cos(t) - 5 * math.cos(2*t) - 2 * math.cos(3*t) - math.cos(4*t))
        pts2.append((cx2 + x * s2, cy2 + y * s2))
    h_draw2.polygon(pts2, fill=(255, 255, 255, 255), outline=(215, 210, 202, 255), width=2)
    h_canvas.paste(qr_img, (30, 30), qr_img)
    
    paper2 = Image.new("RGB", (uw + 60, uh + 60), (250, 248, 244))
    paper2.paste(h_canvas, (0, 0), h_canvas)
    paper2.save("output/heart_qr_style2.png")
    val2, _, _ = detector.detectAndDecode(np.array(paper2))
    print("Style 2 (Heart badge + Upright QR):", val2)

    # Style 3: Pure Heart-shaped QR (where QR modules are masked into a heart)
    # If we add white border around finder patterns inside the heart
    
if __name__ == "__main__":
    test_heart_styles()

