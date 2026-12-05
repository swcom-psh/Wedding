"""
Test creating a heart-shaped QR code filled with QR-style patterns:
Core QR code in the center + surrounded by QR pattern filling the heart shape.
"""
import qrcode
from PIL import Image, ImageDraw
import cv2
import numpy as np
import math
import random

detector = cv2.QRCodeDetector()
url = "https://swcom-psh.github.io/Wedding/"

def get_heart_mask(w, h):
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

# 1. Generate core QR code with High error correction
qr = qrcode.QRCode(
    version=1, # 21x21 modules
    error_correction=qrcode.constants.ERROR_CORRECT_H,
    box_size=12,
    border=0 # We will handle quiet zone
)
qr.add_data(url)
qr.make(fit=True)
matrix = qr.get_matrix() # 21x21 bool list
N = len(matrix)
print("QR matrix dimension:", N) # 21

def test_heart_pattern(rotation=0, quiet_zone_modules=1.5, pattern_type="grid"):
    module_size = 12
    # We want a heart that envelops the QR
    # QR width = 21 * 12 = 252px
    heart_w, heart_h = 560, 560
    canvas = Image.new("RGBA", (heart_w, heart_h), (255, 255, 255, 255))
    
    # Grid of modules over the entire canvas
    # Let's align the grid with the center QR code!
    cx, cy = heart_w // 2, int(heart_h * 0.44)
    
    # Generate core QR image with quiet zone
    qz = int(module_size * quiet_zone_modules)
    core_w = N * module_size + qz * 2
    core_img = Image.new("RGBA", (core_w, core_w), (255, 255, 255, 255))
    cdraw = ImageDraw.Draw(core_img)
    
    for r in range(N):
        for c in range(N):
            if matrix[r][c]:
                x0 = qz + c * module_size
                y0 = qz + r * module_size
                cdraw.rectangle((x0, y0, x0 + module_size - 1, y0 + module_size - 1), fill=(42, 40, 38, 255))
                
    if rotation == 45:
        core_rot = core_img.rotate(45, resample=Image.Resampling.BICUBIC, expand=True, fillcolor=(255, 255, 255, 255))
        rw, rh = core_rot.size
        # Paste core onto canvas
        px = (heart_w - rw) // 2
        py = cy - rh // 2
        canvas.paste(core_rot, (px, py))
    else:
        px = (heart_w - core_w) // 2
        py = cy - core_w // 2
        canvas.paste(core_img, (px, py))
        
    # Now fill the outside area with QR-like modules on the same grid!
    # Heart mask
    mask, pts = get_heart_mask(heart_w, heart_h)
    
    # We can fill the background canvas with decorative QR modules
    # But only inside the heart mask, and NOT inside the core QR area!
    draw_bg = ImageDraw.Draw(canvas)
    
    # Fill grid outside core
    random.seed(42)
    for gy in range(0, heart_h, module_size):
        for gx in range(0, heart_w, module_size):
            # Check if inside heart
            center_pt = (gx + module_size//2, gy + module_size//2)
            if mask.getpixel(center_pt) > 128:
                # Check if outside core QR
                # If rotation == 0:
                if rotation == 0:
                    in_core = (px <= center_pt[0] <= px + core_w) and (py <= center_pt[1] <= py + core_w)
                else:
                    # In diamond
                    dx = abs(center_pt[0] - heart_w // 2)
                    dy = abs(center_pt[1] - cy)
                    in_core = (dx + dy) <= (core_w / math.sqrt(2))
                    
                if not in_core:
                    # Random QR-like pattern (50% density, with some 2x1 or 1x2 chunks like real QR)
                    if random.random() < 0.48:
                        draw_bg.rectangle((gx, gy, gx + module_size - 1, gy + module_size - 1), fill=(42, 40, 38, 255))

    # Composite onto paper with heart mask
    paper = Image.new("RGBA", (heart_w, heart_h), (250, 248, 244, 255))
    final = Image.composite(canvas, paper, mask)
    
    # Draw heart outline
    fdraw = ImageDraw.Draw(final)
    fdraw.polygon(pts, outline=(42, 40, 38, 255), width=2)
    
    # Test decode
    cv_img = cv2.cvtColor(np.array(final.convert("RGB")), cv2.COLOR_RGB2BGR)
    val, pts_found, _ = detector.detectAndDecode(cv_img)
    return val, final

print("Testing configurations...")
for rot in [0, 45]:
    for qz in [1.0, 1.5, 2.0, 2.5]:
        val, img = test_heart_pattern(rotation=rot, quiet_zone_modules=qz)
        print(f"Rot: {rot}°, QZ: {qz} modules => Decoded: '{val}'")
        if val:
            img.save(f"output/heart_filled_rot{rot}_qz{qz}.png")

