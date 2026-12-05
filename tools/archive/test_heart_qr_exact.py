"""
Test exact geometry:
Ensure the core QR code + quiet zone is 100% INSIDE the heart mask (below cleft, above tip, between sides).
"""
import qrcode
from PIL import Image, ImageDraw
import cv2
import numpy as np
import math
import random

url = "https://swcom-psh.github.io/Wedding/"
detector = cv2.QRCodeDetector()

# Generate QR code
qr = qrcode.QRCode(
    version=1,
    error_correction=qrcode.constants.ERROR_CORRECT_M,
    box_size=6, # Smaller module size so QR is compact
    border=0
)
qr.add_data(url)
qr.make(fit=True)
matrix = qr.get_matrix()
N = len(matrix) # 29
module_size = 6
qw = N * module_size # 174px

print(f"QR Dimension: {N}x{N} modules, size = {qw}px")

def build_perfect_heart_with_qr_texture(qz_mod=1.5, rot=0):
    # Heart curve parameters
    # Let's create a heart where the core QR fits completely below the cleft
    # Core height = qw
    # If core sits from y_top to y_bottom:
    # Heart canvas: 600 x 600
    cw, ch = 600, 600
    cx = cw // 2
    
    # We want a generous scale so the heart wraps around the QR with plenty of room
    scale = 16.5 # Heart width ~ 528px, height ~ 500px
    # Cleft is at cy - 5 * scale
    # If cy = 290, cleft is at 290 - 82 = 208
    # Bottom tip is at cy + 17 * scale = 290 + 280 = 570
    cy = 280
    cleft_y = int(cy - 5.5 * scale) # ~189
    
    # Place core QR below cleft with margin
    core_y = cleft_y + 16 # ~205
    core_x = cx - qw // 2 # 300 - 87 = 213
    
    # Check bottom: core_y + qw = 205 + 174 = 379 (well above 570!)
    # Check sides: x=213..387 (well within 300 +- 260!)
    
    # Generate heart mask
    mask = Image.new("L", (cw, ch), 0)
    draw_m = ImageDraw.Draw(mask)
    pts = []
    for deg in range(360):
        t = math.radians(deg)
        x = 16 * (math.sin(t) ** 3)
        y = -(13 * math.cos(t) - 5 * math.cos(2*t) - 2 * math.cos(3*t) - math.cos(4*t))
        pts.append((cx + x * scale, cy + y * scale))
    draw_m.polygon(pts, fill=255)
    
    # Verify that core QR is 100% inside mask!
    qz_px = int(module_size * qz_mod)
    rect = (core_x - qz_px, core_y - qz_px, core_x + qw + qz_px, core_y + qw + qz_px)
    # Sample all 4 corners and midpoints
    test_pts = [
        (rect[0], rect[1]), (rect[2], rect[1]),
        (rect[0], rect[3]), (rect[2], rect[3]),
        (cx, rect[1])
    ]
    all_inside = all(mask.getpixel(p) == 255 for p in test_pts)
    print(f"Core QR 100% inside heart mask: {all_inside}")
    
    # Create canvas
    canvas = Image.new("RGBA", (cw, ch), (255, 255, 255, 255))
    draw_c = ImageDraw.Draw(canvas)
    
    # 1. Fill surrounding heart area with QR modules on the SAME grid!
    # Grid offset: align with core_x, core_y
    random.seed(777)
    for gy in range(core_y % module_size - module_size * 10, ch, module_size):
        for gx in range(core_x % module_size - module_size * 10, cw, module_size):
            pt = (gx + module_size // 2, gy + module_size // 2)
            if 0 <= pt[0] < cw and 0 <= pt[1] < ch:
                if mask.getpixel(pt) > 128:
                    # Check if inside core rect
                    if not (rect[0] <= pt[0] <= rect[2] and rect[1] <= pt[1] <= rect[3]):
                        if random.random() < 0.46:
                            draw_c.rectangle((gx, gy, gx + module_size - 1, gy + module_size - 1), fill=(42, 40, 38, 255))
                            
    # 2. Draw clean white quiet zone for core
    draw_c.rectangle((rect[0], rect[1], rect[2] - 1, rect[3] - 1), fill=(255, 255, 255, 255))
    
    # 3. Paste actual QR code
    qr_img = qr.make_image(fill_color=(42, 40, 38), back_color=(255, 255, 255)).convert("RGBA")
    canvas.paste(qr_img, (core_x, core_y))
    
    # 4. Composite onto warm paper texture
    paper = Image.new("RGBA", (cw, ch), (250, 248, 244, 255))
    final = Image.composite(canvas, paper, mask)
    
    # 5. Heart border
    fdraw = ImageDraw.Draw(final)
    fdraw.polygon(pts, outline=(42, 40, 38, 255), width=2)
    
    # 6. Test OpenCV scan!
    cv_img = cv2.cvtColor(np.array(final.convert("RGB")), cv2.COLOR_RGB2BGR)
    val, pts_found, _ = detector.detectAndDecode(cv_img)
    print(f"Decode result: '{val}'")
    if val:
        final.save("output/heart_filled_perfect.png")
        print("SUCCESS! Saved output/heart_filled_perfect.png")
    return val, final

if __name__ == "__main__":
    for qz in [1.0, 1.2, 1.5, 2.0]:
        print(f"\n--- Testing QZ = {qz} ---")
        build_perfect_heart_with_qr_texture(qz_mod=qz)

