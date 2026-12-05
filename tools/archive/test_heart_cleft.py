"""
Test placing QR code so all 3 finder patterns are 100% safe inside the heart contour!
"""
import qrcode
from PIL import Image, ImageDraw
import cv2
import numpy as np
import math

def test_safe_heart_mask():
    detector = cv2.QRCodeDetector()
    url = "https://swcom-psh.github.io/Wedding/"
    
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=12,
        border=3
    )
    qr.add_data(url)
    qr.make(fit=True)
    qr_img = qr.make_image(fill_color=(40, 38, 36), back_color=(255, 255, 255)).convert("RGBA")
    
    qr_rot = qr_img.rotate(45, resample=Image.Resampling.BICUBIC, expand=True, fillcolor=(255, 255, 255, 255))
    rw, rh = qr_rot.size
    
    # We design a heart where the cleft is shallow enough that the top finder pattern is NEVER touched!
    # Heart parametric curve with adjustable cleft depth:
    cw, ch = rw + 60, rh + 60
    cx = cw / 2
    cy = ch * 0.49
    
    # Let's test a custom heart polygon that perfectly wraps the diamond:
    # Top has two lobes, cleft dips down but stops above the top corner of the diamond!
    top_diamond_y = int(cy - rh / 2) + 20
    
    mask = Image.new("L", (cw, ch), 0)
    mdraw = ImageDraw.Draw(mask)
    
    # Beautiful heart curve
    s = cw / 31.0
    pts = []
    for deg in range(360):
        t = math.radians(deg)
        x = 16 * (math.sin(t) ** 3)
        # Flatten the cleft slightly: instead of -cos(4t), make cleft gentler
        y = -(13 * math.cos(t) - 5 * math.cos(2*t) - 2 * math.cos(3*t) - 0.5 * math.cos(4*t))
        pts.append((cx + x * s, cy + y * s))
        
    mdraw.polygon(pts, fill=255)
    
    # Paste rotated QR
    canvas = Image.new("RGBA", (cw, ch), (255, 255, 255, 255))
    qx = (cw - rw) // 2
    qy = int(cy - rh / 2) + 12
    canvas.paste(qr_rot, (qx, qy))
    
    # Clip by heart mask onto paper bg
    paper = Image.new("RGBA", (cw, ch), (250, 248, 244, 255))
    heart_qr = Image.composite(canvas, paper, mask)
    
    # Draw heart border
    pdraw = ImageDraw.Draw(heart_qr)
    pdraw.polygon(pts, outline=(200, 195, 188, 255), width=2)
    
    val, _, _ = detector.detectAndDecode(np.array(heart_qr.convert("RGB")))
    print("Heart QR with shallow cleft decode result:", val)
    if val:
        heart_qr.save("output/heart_qr_pure.png")
        print("SUCCESS! Saved output/heart_qr_pure.png")
    return val

if __name__ == "__main__":
    test_safe_heart_mask()

