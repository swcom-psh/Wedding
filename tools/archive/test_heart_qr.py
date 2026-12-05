"""
Test heart QR code generation and scannability using OpenCV QRCodeDetector
"""
import qrcode
from PIL import Image, ImageDraw
import cv2
import numpy as np

def make_heart_mask(size):
    # Draw a clean parametric heart on RGBA
    mask = Image.new("L", (size, size), 0)
    draw = ImageDraw.Draw(mask)
    
    # Parametric heart:
    # x = 16 sin^3(t)
    # y = -(13 cos(t) - 5 cos(2t) - 2 cos(3t) - cos(4t))
    pts = []
    import math
    cx, cy = size / 2, size * 0.46
    scale = size / 34.0
    for i in range(360):
        t = math.radians(i)
        x = 16 * (math.sin(t) ** 3)
        y = -(13 * math.cos(t) - 5 * math.cos(2*t) - 2 * math.cos(3*t) - math.cos(4*t))
        pts.append((cx + x * scale, cy + y * scale))
        
    draw.polygon(pts, fill=255)
    return mask

def test_qr():
    url = "https://swcom-psh.github.io/Wedding/"
    qr = qrcode.QRCode(
        version=2,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=12,
        border=2
    )
    qr.add_data(url)
    qr.make(fit=True)
    qr_img = qr.make_image(fill_color="black", back_color="white").convert("RGBA")
    
    detector = cv2.QRCodeDetector()
    
    # Test 1: standard upright QR inside heart
    size = qr_img.width
    mask = make_heart_mask(size)
    
    # Composite onto white background
    white_bg = Image.new("RGBA", (size, size), (255, 255, 255, 255))
    heart_qr_1 = Image.composite(qr_img, white_bg, mask)
    heart_qr_1.save("output/heart_qr_test1.png")
    
    # Test decode with cv2
    np_img = np.array(heart_qr_1.convert("RGB"))
    val1, _, _ = detector.detectAndDecode(np_img)
    print("Test 1 (upright masked) decode:", val1)
    
    # Test 2: Rotated 45 degrees inside heart (like reference)
    qr_rot = qr_img.rotate(45, resample=Image.Resampling.BICUBIC, expand=True, fillcolor=(255, 255, 255, 255))
    mask2 = make_heart_mask(qr_rot.width)
    white_bg2 = Image.new("RGBA", qr_rot.size, (255, 255, 255, 255))
    heart_qr_2 = Image.composite(qr_rot, white_bg2, mask2)
    heart_qr_2.save("output/heart_qr_test2.png")
    
    np_img2 = np.array(heart_qr_2.convert("RGB"))
    val2, _, _ = detector.detectAndDecode(np_img2)
    print("Test 2 (rotated 45 masked) decode:", val2)
    
    # Test 3: Subtle heart border around standard QR or high scannability design
    # A heart outline enclosing the QR code with heart-shaped background
    h_canvas = Image.new("RGBA", (size + 80, size + 80), (255, 255, 255, 255))
    mask3 = make_heart_mask(size + 80)
    # Draw soft heart background tint or outline
    h_draw = ImageDraw.Draw(h_canvas)
    
    # Let's see which one decoded
    return val1, val2

if __name__ == "__main__":
    test_qr()

