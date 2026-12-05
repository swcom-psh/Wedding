from PIL import Image, ImageDraw, ImageFont
import os

W, H = 1200, 800
im = Image.new("RGB", (W, H), (250, 248, 244))
draw = ImageDraw.Draw(im)

test_fonts = [
    ("Ink Free", "C:/Windows/Fonts/Inkfree.ttf", 36),
    ("Segoe Script", "C:/Windows/Fonts/segoesc.ttf", 30),
    ("Nanum Pen Script", "tools/fonts/NanumPenScript-Regular.ttf", 42),
    ("KCC Eunyoung", "tools/fonts/pinterest/KCCEunyoung.ttf", 46),
    ("Kyobo 2022", "tools/fonts/pinterest/KyoboHand2022.ttf", 36),
    ("Nanum Brush", "tools/fonts/NanumBrushScript.ttf", 38),
]

y = 40
for label, path, size in test_fonts:
    if os.path.exists(path):
        f = ImageFont.truetype(path, size)
        f_lbl = ImageFont.truetype("C:/Windows/Fonts/georgia.ttf", 18)
        draw.text((40, y), f"[{label}]", font=f_lbl, fill=(130, 120, 110))
        draw.text((220, y - 5), "13 Feb, 2027       Sanghyun and Gagyeong", font=f, fill=(40, 38, 36))
    y += 110

im.save("C:/Users/pshyu/.gemini/antigravity/brain/90308072-c840-4aae-9a8e-acf47a12716f/script_font_test.png")
print("Script font test saved")

