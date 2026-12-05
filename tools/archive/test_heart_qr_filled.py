"""
Test creating the exact Heart QR requested by the user:
- Heart shape filled with QR-code-like modules
- Real working QR code embedded in the center with 0.8 - 1.5 module quiet zone
- Masked into heart silhouette on paper background
"""
import qrcode
from PIL import Image, ImageDraw
import cv2
import numpy as np
import math
import random

url = "https://swcom-psh.github.io/Wedding/"
detector = cv2.QRCodeDetector()

def make_heart_mask(w, h):
    mask = Image.new("L", (w, h), 0)
    draw = ImageDraw.Draw(mask)
    cx, cy = w / 2, h * 0.44
    scale = min(w, h) / 32.5
    pts = []
    for deg in range(360):
        t = math.radians(deg)
        x = 16 * (math.sin(t) ** 3)
        y = -(13 * math.cos(t) - 5 * math.cos(2*t) - 2 * math.cos(3*t) - math.cos(4*t))
        pts.append((cx + x * scale, cy + y * scale))
    draw.polygon(pts, fill=255)
    return mask, pts

def test_heart_surrounded(rotation=0, qz_mod=1.0, box_size=8, error_correction="M"):
    ec = qrcode.constants.ERROR_CORRECT_M if error_correction == "M" else qrcode.constants.ERROR_CORRECT_Q
    qr = qrcode.QRCode(
        error_correction=ec,
        box_size=box_size,
        border=0
    )
    qr.add_data(url)
    qr.make(fit=True)
    qr_img = qr.make_image(fill_color=(42, 40, 38), back_color=(255, 255, 255)).convert("RGBA")
    qw, qh = qr_img.size
    
    # We want a heart that envelops the QR comfortably
    # If rotation == 45, diagonal is qw * sqrt(2)
    if rotation == 45:
        qr_rot = qr_img.rotate(45, resample=Image.Resampling.BICUBIC, expand=True, fillcolor=(255, 255, 255, 0))
        rw, rh = qr_rot.size
        # Heart canvas size
        canvas_size = int(max(rw, rh) * 1.45)
    else:
        canvas_size = int(qw * 1.55)
        
    canvas = Image.new("RGBA", (canvas_size, canvas_size), (255, 255, 255, 255))
    draw = ImageDraw.Draw(canvas)
    
    # Grid of modules matching box_size
    cx = canvas_size // 2
    cy = int(canvas_size * 0.44)
    
    # Get heart mask
    mask, heart_pts = make_heart_mask(canvas_size, canvas_size)
    
    # Fill heart area with decorative QR-like modules on the exact grid
    random.seed(101)
    
    # Generate random QR module pattern across the canvas
    for gy in range(0, canvas_size, box_size):
        for gx in range(0, canvas_size, box_size):
            pt = (gx + box_size // 2, gy + box_size // 2)
            if mask.getpixel(pt) > 128:
                # Random QR pattern
                if random.random() < 0.48:
                    draw.rectangle((gx, gy, gx + box_size - 1, gy + box_size - 1), fill=(42, 40, 38, 255))
                    
    # Now place the REAL QR code in the center!
    qz_px = int(box_size * qz_mod)
    if rotation == 45:
        # For rotated QR, we need a white diamond or circle quiet zone
        # Clear diamond area
        rx = cx - rw // 2
        ry = cy - rh // 2
        
        # White backing for rotated QR + quiet zone
        # We can draw an expanded diamond
        d_expand = qz_px
        diamond_pts = [
            (cx, ry - d_expand),
            (cx + rw // 2 + d_expand, cy),
            (cx, ry + rh + d_expand),
            (cx - rw // 2 - d_expand, cy)
        ]
        draw.polygon(diamond_pts, fill=(255, 255, 255, 255))
        canvas.paste(qr_rot, (rx, ry), qr_rot)
    else:
        # Upright QR: square quiet zone
        core_x = cx - qw // 2
        core_y = cy - qh // 2
        # White quiet zone rectangle
        draw.rectangle((core_x - qz_px, core_y - qz_px, core_x + qw + qz_px - 1, core_y + qh + qz_px - 1), fill=(255, 255, 255, 255))
        canvas.paste(qr_img, (core_x, core_y))
        
    # Composite onto paper
    paper = Image.new("RGBA", (canvas_size, canvas_size), (250, 248, 244, 255))
    final = Image.composite(canvas, paper, mask)
    
    # Heart border
    fdraw = ImageDraw.Draw(final)
    fdraw.polygon(heart_pts, outline=(42, 40, 38, 255), width=2)
    
    # Test scan with OpenCV
    cv_img = cv2.cvtColor(np.array(final.convert("RGB")), cv2.COLOR_RGB2BGR)
    val, pts_found, _ = detector.detectAndDecode(cv_img)
    return val, final

print("Testing Heart QR with dummy surroundings...")
for rot in [0, 45]:
    for qz in [1.0, 1.5, 2.0]:
        val, img = test_heart_surrounded(rotation=rot, qz_mod=qz, box_size=8)
        print(f"Rot: {rot}°, QZ: {qz} mod => Decoded: '{val}'")
        if val:
            img.save(f"output/heart_qr_surrounded_rot{rot}_qz{qz}.png")

