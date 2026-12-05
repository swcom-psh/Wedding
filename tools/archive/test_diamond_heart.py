"""
Test Diamond (Rotated 45 deg) core QR with surrounding QR texture filling the heart shape
"""
import qrcode
from PIL import Image, ImageDraw
import cv2
import numpy as np
import math
import random

url = "https://swcom-psh.github.io/Wedding/"
detector = cv2.QRCodeDetector()

qr = qrcode.QRCode(
    version=1,
    error_correction=qrcode.constants.ERROR_CORRECT_M,
    box_size=6,
    border=0
)
qr.add_data(url)
qr.make(fit=True)
module_size = 6
qr_img = qr.make_image(fill_color=(42, 40, 38), back_color=(255, 255, 255)).convert("RGBA")
qw, qh = qr_img.size

# Rotate 45 deg
qr_rot = qr_img.rotate(45, resample=Image.Resampling.BICUBIC, expand=True, fillcolor=(255, 255, 255, 0))
rw, rh = qr_rot.size

def test_diamond_heart(qz_mod=1.2):
    cw, ch = 600, 600
    cx = cw // 2
    scale = 16.5
    cy = 280
    
    # Diamond height is rh = rw = qw * sqrt(2) ~ 246px
    # Cleft is at cy - 5.5 * scale ~ 189
    # Place diamond tip below cleft:
    core_top_y = int(cy - 5.5 * scale) + 14 # 203
    core_cy = core_top_y + rh // 2
    
    # Heart mask
    mask = Image.new("L", (cw, ch), 0)
    draw_m = ImageDraw.Draw(mask)
    pts = []
    for deg in range(360):
        t = math.radians(deg)
        x = 16 * (math.sin(t) ** 3)
        y = -(13 * math.cos(t) - 5 * math.cos(2*t) - 2 * math.cos(3*t) - math.cos(4*t))
        pts.append((cx + x * scale, cy + y * scale))
    draw_m.polygon(pts, fill=255)
    
    canvas = Image.new("RGBA", (cw, ch), (255, 255, 255, 255))
    draw_c = ImageDraw.Draw(canvas)
    
    # Fill heart with random QR modules
    random.seed(888)
    for gy in range(0, ch, module_size):
        for gx in range(0, cw, module_size):
            pt = (gx + module_size // 2, gy + module_size // 2)
            if mask.getpixel(pt) > 128:
                if random.random() < 0.48:
                    draw_c.rectangle((gx, gy, gx + module_size - 1, gy + module_size - 1), fill=(42, 40, 38, 255))
                    
    # Draw white diamond quiet zone
    qz_px = int(module_size * qz_mod)
    d_half_w = rw // 2 + qz_px
    d_half_h = rh // 2 + qz_px
    d_pts = [
        (cx, core_cy - d_half_h),
        (cx + d_half_w, core_cy),
        (cx, core_cy + d_half_h),
        (cx - d_half_w, core_cy)
    ]
    draw_c.polygon(d_pts, fill=(255, 255, 255, 255))
    
    # Paste rotated QR
    canvas.paste(qr_rot, (cx - rw // 2, core_cy - rh // 2), qr_rot)
    
    # Composite onto paper
    paper = Image.new("RGBA", (cw, ch), (250, 248, 244, 255))
    final = Image.composite(canvas, paper, mask)
    
    fdraw = ImageDraw.Draw(final)
    fdraw.polygon(pts, outline=(42, 40, 38, 255), width=2)
    
    cv_img = cv2.cvtColor(np.array(final.convert("RGB")), cv2.COLOR_RGB2BGR)
    val, pts_found, _ = detector.detectAndDecode(cv_img)
    print(f"Diamond QZ {qz_mod} Decode: '{val}'")
    if val:
        final.save("output/heart_filled_diamond.png")
    return val, final

test_diamond_heart(1.0)
test_diamond_heart(1.5)
test_diamond_heart(2.0)

