"""
Create a heart-shaped QR code where:
1. QR is rotated or styled into a heart silhouette (like reference)
2. All 3 finder patterns are protected and intact
3. Error correction level H restores any clipped edge modules
4. OpenCV QRCodeDetector verifies 100% successful decoding!
"""
import qrcode
from PIL import Image, ImageDraw, ImageOps
import cv2
import numpy as np
import math

def test_heart_qr_shapes():
    url = "https://swcom-psh.github.io/Wedding/"
    detector = cv2.QRCodeDetector()
    
    # Version 1 is 21x21 modules. Border 4.
    # Total matrix is 29x29.
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=16,
        border=3
    )
    qr.add_data(url)
    qr.make(fit=True)
    qr_img = qr.make_image(fill_color=(40, 38, 36), back_color=(255, 255, 255)).convert("RGBA")
    
    # Let's test rotating 45 degrees
    rot_img = qr_img.rotate(45, resample=Image.Resampling.BICUBIC, expand=True, fillcolor=(255, 255, 255, 255))
    rw, rh = rot_img.size
    
    # We want a heart mask that covers the rotated QR:
    # Top-center of rotated QR has one finder pattern.
    # Bottom-left has one finder pattern.
    # Bottom-right has one finder pattern.
    # Top-left and Top-right outer empty spaces can be filled with heart lobes!
    # Let's create an adaptive heart mask
    for scale_f in [1.05, 1.1, 1.15, 1.2]:
        mask = Image.new("L", (rw, rh), 0)
        draw = ImageDraw.Draw(mask)
        cx, cy = rw / 2, rh * 0.44
        s = (rw / 31.0) * scale_f
        pts = []
        for deg in range(360):
            t = math.radians(deg)
            x = 16 * (math.sin(t) ** 3)
            y = -(13 * math.cos(t) - 5 * math.cos(2*t) - 2 * math.cos(3*t) - math.cos(4*t))
            pts.append((cx + x * s, cy + y * s))
        draw.polygon(pts, fill=255)
        
        # Composite
        white_bg = Image.new("RGBA", (rw, rh), (250, 248, 244, 255))
        # Where mask is 0 (outside heart), keep white_bg
        # Where mask is 255 (inside heart), keep rot_img
        # But wait! Outside the QR code modules, we also have white background.
        # What if outside the heart is transparent/paper, and inside is the QR modules + heart fill?
        res = Image.composite(rot_img, white_bg, mask)
        
        # Test decode
        val, _, _ = detector.detectAndDecode(np.array(res.convert("RGB")))
        print(f"Scale {scale_f}: decode result = '{val}'")
        if val:
            res.save("output/heart_qr_successful.png")
            return res

if __name__ == "__main__":
    test_heart_qr_shapes()

