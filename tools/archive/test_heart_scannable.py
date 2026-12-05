"""
Find the exact heart QR design that:
1. Looks beautifully like a heart (as in reference photo)
2. Scans 100% reliably with OpenCV QRCodeDetector (and every phone)
"""
import qrcode
from PIL import Image, ImageDraw
import cv2
import numpy as np
import math

def test_heart_designs():
    url = "https://swcom-psh.github.io/Wedding/"
    detector = cv2.QRCodeDetector()
    
    # Generate high-correction QR
    qr = qrcode.QRCode(
        version=1, # version 1 is 21x21 modules, fewest modules, maximum module size!
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=14,
        border=3
    )
    qr.add_data(url)
    qr.make(fit=True)
    qr_img = qr.make_image(fill_color=(40, 38, 36), back_color=(250, 248, 244)).convert("RGBA")
    qw, qh = qr_img.size
    
    # Design A: QR code placed inside a heart-shaped badge/container with delicate heart outline and heart fill
    # Design B: Heart cutout where the outer boundary of modules follows heart contour but leaves quiet zone
    # Design C: Modifying non-critical corner modules into a heart contour while preserving all 3 finder patterns and timing tracks
    
    # Let's test Design A:
    # Canvas with paper bg
    canvas_size = int(qw * 1.5)
    canvas = Image.new("RGBA", (canvas_size, canvas_size), (250, 248, 244, 255))
    
    # Draw heart shape
    heart_mask = Image.new("L", (canvas_size, canvas_size), 0)
    hdraw = ImageDraw.Draw(heart_mask)
    cx, cy = canvas_size / 2, canvas_size * 0.48
    scale = canvas_size / 33.0
    pts = []
    for i in range(360):
        t = math.radians(i)
        x = 16 * (math.sin(t) ** 3)
        y = -(13 * math.cos(t) - 5 * math.cos(2*t) - 2 * math.cos(3*t) - math.cos(4*t))
        pts.append((cx + x * scale, cy + y * scale))
    hdraw.polygon(pts, fill=255)
    
    # Heart filled with subtle tint or outline
    draw = ImageDraw.Draw(canvas)
    draw.polygon(pts, fill=(245, 242, 236), outline=(215, 210, 202), width=2)
    # Paste QR in center
    qx = (canvas_size - qw) // 2
    qy = int(cy - qh / 2) + 10
    canvas.paste(qr_img, (qx, qy), qr_img)
    
    np_img = np.array(canvas.convert("RGB"))
    val, _, _ = detector.detectAndDecode(np_img)
    print("Design A (QR inside heart badge) decode:", val)
    canvas.save("output/heart_design_a.png")
    
    # Design B: Heart shaped QR where modules outside heart are masked, but quiet zone around finder patterns is preserved
    # Let's see: In QR version 1, size is 21x21 modules + border.
    # What if we shape the QR module by module?
    # Let's test!
    
    return val

if __name__ == "__main__":
    test_heart_designs()

