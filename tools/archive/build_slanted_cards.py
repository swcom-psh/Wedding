"""
Build high-resolution 300 DPI print-ready paper wedding invitation cards (105mm x 155mm)
matching user's request:
- Slanted (italic) handwriting font
- Top-left aligned with photo: '13 Feb, 2027'
- Centered full-color photo (02.jpg)
- Bottom right-aligned under photo: 'from' + 'Sanghyun and Gagyeong'
"""
import os
import random
import math
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
import qrcode

CARD_W = 1240  # 105mm at 300 DPI
CARD_H = 1831  # 155mm at 300 DPI

# Colors
BG_WARM = (250, 248, 244)
INK_DARK = (42, 40, 38)
INK_MED = (95, 90, 85)
BORDER_COL = (222, 218, 212)

def make_paper_texture(w, h, base_color=BG_WARM):
    base = Image.new("RGB", (w, h), base_color)
    noise = Image.new("L", (w // 2, h // 2))
    noise_data = [random.randint(122, 134) for _ in range((w // 2) * (h // 2))]
    noise.putdata(noise_data)
    noise = noise.resize((w, h), Image.Resampling.BILINEAR)
    grain = Image.merge("RGB", (noise, noise, noise))
    return Image.blend(base, grain, 0.03)

def render_slanted_text(text, font, fill, slant_deg=13):
    dummy = Image.new('RGBA', (10, 10))
    d = ImageDraw.Draw(dummy)
    bb = d.textbbox((0, 0), text, font=font)
    tw = bb[2] - bb[0]
    th = bb[3] - bb[1]
    pad = 30
    im = Image.new('RGBA', (tw + pad * 2, th + pad * 2), (0, 0, 0, 0))
    idraw = ImageDraw.Draw(im)
    idraw.text((pad - bb[0], pad - bb[1]), text, font=font, fill=fill)
    
    # Shear rightward: top leans right
    s = math.tan(math.radians(slant_deg))
    out_w = im.width + int(im.height * s)
    out_h = im.height
    matrix = (1, s, -im.height * s, 0, 1, 0)
    slanted = im.transform((out_w, out_h), Image.Transform.AFFINE, matrix, resample=Image.Resampling.BILINEAR)
    
    # Effective visible width/height
    vis_w = tw + int(th * s)
    return slanted, pad, vis_w, th

def build_front_slanted_right_aligned(photo_path="img/gallery/02.jpg", slant_deg=13):
    card = make_paper_texture(CARD_W, CARD_H)
    draw = ImageDraw.Draw(card)
    
    # 1. Photo Dimensions & Placement
    photo_w = 720
    photo_h = 1000
    px = (CARD_W - photo_w) // 2  # 260
    py = 280
    photo_right = px + photo_w   # 980
    
    im = Image.open(photo_path).convert("RGB")
    tgt_ratio = photo_w / photo_h
    crop_h = int(im.width / tgt_ratio)
    top_y = 50
    im_cropped = im.crop((0, top_y, im.width, top_y + crop_h))
    photo = im_cropped.resize((photo_w, photo_h), Image.Resampling.LANCZOS)
    
    enh = ImageEnhance.Contrast(photo)
    photo = enh.enhance(1.04)
    enh = ImageEnhance.Color(photo)
    photo = enh.enhance(1.02)
    
    card.paste(photo, (px, py))
    draw.rectangle((px - 1, py - 1, px + photo_w, py + photo_h), outline=BORDER_COL, width=1)
    
    # 2. Top-left Date: '13 Feb, 2027' (Slanted, aligned with left edge px)
    font_date = ImageFont.truetype("C:/Windows/Fonts/Inkfree.ttf", 42)
    date_im, d_pad, d_vis_w, _ = render_slanted_text("13 Feb, 2027", font_date, INK_DARK, slant_deg=slant_deg)
    card.paste(date_im, (px - d_pad + 2, py - 70 - d_pad), date_im)
    
    # 3. Bottom Text: 'from' and 'Sanghyun and Gagyeong'
    # Slanted, right-aligned with photo_right
    font_names = ImageFont.truetype("C:/Windows/Fonts/Inkfree.ttf", 46)
    font_from = ImageFont.truetype("C:/Windows/Fonts/Inkfree.ttf", 28)
    
    names_im, n_pad, n_vis_w, _ = render_slanted_text("Sanghyun and Gagyeong", font_names, INK_DARK, slant_deg=slant_deg)
    from_im, f_pad, f_vis_w, _ = render_slanted_text("from", font_from, INK_MED, slant_deg=slant_deg)
    
    # Right-aligned so the end of 'Gagyeong' aligns with the photo's right edge
    target_right_x = photo_right - 4
    names_paste_x = target_right_x - n_vis_w - n_pad
    names_paste_y = py + photo_h + 95 - n_pad
    
    card.paste(names_im, (names_paste_x, names_paste_y), names_im)
    
    # 'from' tag above 'Gagyeong' on the right
    from_paste_x = target_right_x - f_vis_w - f_pad - 12
    from_paste_y = names_paste_y - 38
    
    card.paste(from_im, (from_paste_x, from_paste_y), from_im)
    
    return card

# -------------------------------------------------------------
# REALISTIC PINTEREST MOCKUP GENERATOR
# -------------------------------------------------------------
def make_mockup(front_card, back_card):
    mw, mh = 2500, 1700
    mockup = Image.new("RGB", (mw, mh), (243, 240, 235))
    
    disp_h = 1320
    disp_w = int(CARD_W * (disp_h / CARD_H))
    
    f_scaled = front_card.resize((disp_w, disp_h), Image.Resampling.LANCZOS)
    b_scaled = back_card.resize((disp_w, disp_h), Image.Resampling.LANCZOS)
    
    gap = 140
    total_w = disp_w * 2 + gap
    start_x = (mw - total_w) // 2
    start_y = (mh - disp_h) // 2
    
    fx = start_x
    fy = start_y
    bx = start_x + disp_w + gap
    by = start_y
    
    shadow_mask = Image.new("RGBA", (mw, mh), (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(shadow_mask)
    
    for offset, blur, alpha in [(22, 28, 40), (36, 52, 25), (10, 14, 55)]:
        sdraw.rectangle((fx + offset//2, fy + offset, fx + disp_w + offset//2, fy + disp_h + offset), fill=(35, 30, 25, alpha))
        sdraw.rectangle((bx + offset//2, by + offset, bx + disp_w + offset//2, by + disp_h + offset), fill=(35, 30, 25, alpha))
        
    shadow_mask = shadow_mask.filter(ImageFilter.GaussianBlur(28))
    mockup.paste(shadow_mask, (0, 0), shadow_mask)
    
    mockup.paste(f_scaled, (fx, fy))
    mockup.paste(b_scaled, (bx, by))
    
    mdraw = ImageDraw.Draw(mockup)
    f_spec = ImageFont.truetype("tools/fonts/GowunBatang-Regular.ttf", 26)
    
    mdraw.text((fx, fy - 65), "FRONT (앞면 - 기울임 & 우측 정렬 적용)", font=f_spec, fill=INK_MED)
    mdraw.text((bx, by - 65), "BACK (뒷면)", font=f_spec, fill=INK_MED)
    
    f_foot = ImageFont.truetype("tools/fonts/GowunBatang-Regular.ttf", 24)
    caption = "규격 : 105mm × 155mm (110mm × 160mm 봉투 맞춤 엽서형 1장)"
    bbox = mdraw.textbbox((0, 0), caption, font=f_foot)
    cw = bbox[2] - bbox[0]
    mdraw.text(((mw - cw) // 2, mh - 90), caption, font=f_foot, fill=(145, 140, 134))
    
    return mockup

if __name__ == "__main__":
    from build_paper_cards import build_back
    
    print("1. Generating Front Card (Slanted & Right-aligned)...")
    front_card = build_front_slanted_right_aligned(slant_deg=14)
    front_card.save("output/paper_cards/front_card_300dpi.png")
    
    print("2. Generating Back Card...")
    back_card = build_back("gowun")
    back_card.save("output/paper_cards/back_card_300dpi.png")
    
    print("3. Creating Presentation Mockup...")
    mockup = make_mockup(front_card, back_card)
    mockup.save("output/paper_cards/mockup_slanted_right.jpg", quality=96)
    
    print("Front card and mockup regenerated successfully!")

