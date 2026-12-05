"""
Test render for new reference layout:
- Asymmetric minimal handwriting layout
- Top-left aligned: '13 Feb, 2027'
- Centered color photo 02.jpg
- Bottom: 'from' + 'Sanghyun and Gagyeong'
"""
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
import os
import random

CARD_W = 1240  # 105mm at 300 DPI
CARD_H = 1831  # 155mm at 300 DPI

BG_WARM = (250, 248, 244)
INK_DARK = (42, 40, 38)
INK_MED = (85, 80, 76)
BORDER_COL = (222, 218, 212)

def make_paper_texture(w, h, base_color=BG_WARM):
    base = Image.new("RGB", (w, h), base_color)
    noise = Image.new("L", (w // 2, h // 2))
    noise_data = [random.randint(122, 134) for _ in range((w // 2) * (h // 2))]
    noise.putdata(noise_data)
    noise = noise.resize((w, h), Image.Resampling.BILINEAR)
    grain = Image.merge("RGB", (noise, noise, noise))
    return Image.blend(base, grain, 0.03)

def build_front_ref_style(font_type="segoe"):
    card = make_paper_texture(CARD_W, CARD_H)
    draw = ImageDraw.Draw(card)
    
    # 1. Photo Dimensions & Position
    # In reference: Photo is approx 58% of card width
    photo_w = 700
    photo_h = 980
    px = (CARD_W - photo_w) // 2
    py = 280
    
    # Process 02.jpg in natural warm color
    im = Image.open("img/gallery/02.jpg").convert("RGB")
    tgt_ratio = photo_w / photo_h
    crop_h = int(im.width / tgt_ratio)
    top_y = 50
    im_cropped = im.crop((0, top_y, im.width, top_y + crop_h))
    photo = im_cropped.resize((photo_w, photo_h), Image.Resampling.LANCZOS)
    
    card.paste(photo, (px, py))
    # Delicate 1px frame border
    draw.rectangle((px - 1, py - 1, px + photo_w, py + photo_h), outline=BORDER_COL, width=1)
    
    # 2. Top-left Date: '13 Feb, 2027' or '13 May, 2026' style
    if font_type == "segoe":
        f_date = ImageFont.truetype("C:/Windows/Fonts/segoesc.ttf", 34)
        f_names = ImageFont.truetype("C:/Windows/Fonts/segoesc.ttf", 40)
        f_from = ImageFont.truetype("C:/Windows/Fonts/segoesc.ttf", 26)
    elif font_type == "inkfree":
        f_date = ImageFont.truetype("C:/Windows/Fonts/Inkfree.ttf", 38)
        f_names = ImageFont.truetype("C:/Windows/Fonts/Inkfree.ttf", 46)
        f_from = ImageFont.truetype("C:/Windows/Fonts/Inkfree.ttf", 28)
    else:
        # KCC Eunyoung
        f_date = ImageFont.truetype("tools/fonts/pinterest/KCCEunyoung.ttf", 44)
        f_names = ImageFont.truetype("tools/fonts/pinterest/KCCEunyoung.ttf", 52)
        f_from = ImageFont.truetype("tools/fonts/pinterest/KCCEunyoung.ttf", 32)
        
    date_text = "13 Feb, 2027"
    # Position: top-left aligned with photo
    draw.text((px + 5, py - 60), date_text, font=f_date, fill=INK_DARK)
    
    # 3. Bottom Text: 'from' and 'Sanghyun and Gagyeong'
    names_text = "Sanghyun and Gagyeong"
    bbox_names = draw.textbbox((0, 0), names_text, font=f_names)
    nw = bbox_names[2] - bbox_names[0]
    names_x = (CARD_W - nw) // 2
    names_y = py + photo_h + 105
    
    draw.text((names_x, names_y), names_text, font=f_names, fill=INK_DARK)
    
    # 'from' tag above the bride's name (right side)
    from_x = names_x + nw - 100
    from_y = names_y - 36
    draw.text((from_x, from_y), "from", font=f_from, fill=INK_MED)
    
    return card

if __name__ == "__main__":
    for ft in ["segoe", "inkfree", "eunyoung"]:
        c = build_front_ref_style(font_type=ft)
        c.save(f"output/paper_cards/front_ref_{ft}.png")
    print("Reference style front cards rendered")

