"""
Generate 1번 (French Atelier) and 2번 (Modern Minimal Editorial) with the new studio photo:
- Photo: img/wide.jpg (Bride & Groom with white hydrangeas)
- Color and B&W versions
- 300 DPI print-ready files (105mm x 155mm)
"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import math
import numpy as np
import os

CARD_W = 1240  # 105mm at 300 DPI
CARD_H = 1831  # 155mm at 300 DPI

BG_COTTON = (252, 250, 246)
INK_CHARCOAL = (42, 40, 38)
INK_MUTED = (115, 110, 105)
BORDER_HAIRLINE = (222, 217, 210)

def get_base_paper():
    card = Image.new('RGB', (CARD_W, CARD_H), BG_COTTON)
    noise = np.random.randint(248, 255, (CARD_H, CARD_W), dtype=np.uint8)
    noise_img = Image.fromarray(noise).convert('RGB')
    return Image.blend(card, noise_img, 0.035)

def get_studio_photo(target_w=780, mode="color"):
    im = Image.open("img/wide.jpg").convert("RGB")
    # Natural aspect ratio (1600 x 1066 -> 3:2)
    target_h = int(target_w * im.height / im.width) # ~520px
    resized = im.resize((target_w, target_h), Image.Resampling.LANCZOS)
    
    if mode == "color":
        # Warm, luminous studio film tone
        arr = np.array(resized, dtype=np.float32) / 255.0
        # Gentle curve for creamy highlights and soft shadow
        arr = arr * 0.94 + 0.03
        arr = np.power(arr, 0.96)
        arr = np.clip(arr * 255.0, 0, 255).astype(np.uint8)
        c_img = Image.fromarray(arr)
        enh_con = ImageEnhance.Contrast(c_img).enhance(1.04)
        enh_col = ImageEnhance.Color(enh_con).enhance(1.02)
        return enh_col, target_w, target_h
    elif mode == "bw":
        # Rich, soft silver-gelatin B&W
        bw = ImageEnhance.Color(resized).enhance(0.0)
        bw = ImageEnhance.Contrast(bw).enhance(1.12)
        arr = np.array(bw, dtype=np.float32)
        arr[:, :, 0] = np.clip(arr[:, :, 0] * 1.02 + 4, 0, 255)
        arr[:, :, 1] = np.clip(arr[:, :, 1] * 1.01 + 3, 0, 255)
        arr[:, :, 2] = np.clip(arr[:, :, 2] * 0.97 + 2, 0, 255)
        return Image.fromarray(arr.astype(np.uint8)), target_w, target_h

def render_slanted_hw(text, font, fill=INK_CHARCOAL, slant_deg=9):
    dummy = Image.new('RGBA', (10, 10))
    d = ImageDraw.Draw(dummy)
    bb = d.textbbox((0, 0), text, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    pad = 25
    im = Image.new('RGBA', (tw + pad * 2, th + pad * 2), (0, 0, 0, 0))
    idraw = ImageDraw.Draw(im)
    idraw.text((pad - bb[0], pad - bb[1]), text, font=font, fill=fill)
    s = math.tan(math.radians(slant_deg))
    out_w = im.width + int(im.height * s)
    matrix = (1, s, -im.height * s, 0, 1, 0)
    slanted = im.transform((out_w, im.height), Image.Transform.AFFINE, matrix, resample=Image.Resampling.BILINEAR)
    return slanted, pad, tw + int(th * s), th

# =========================================================================
# 1번: 프렌치 아틀리에 (French Atelier: 상단 날짜 + 우하단 from 서명)
# =========================================================================
def build_style_1_studio(mode="color", photo_w=780):
    card = get_base_paper()
    draw = ImageDraw.Draw(card)
    
    photo, pw, ph = get_studio_photo(photo_w, mode=mode)
    px = (CARD_W - pw) // 2
    py = (CARD_H - ph) // 2 - 80 # perfectly balanced in upper center
    
    card.paste(photo, (px, py))
    draw.rectangle((px - 1, py - 1, px + pw, py + ph), outline=BORDER_HAIRLINE, width=1)
    
    # Top-left handwriting date
    f_hw = ImageFont.truetype("C:/Windows/Fonts/Inkfree.ttf", 46)
    dt_img, pad, _, _ = render_slanted_hw("13 Feb, 2027", f_hw, INK_CHARCOAL, slant_deg=9)
    card.paste(dt_img, (px - pad + 2, py - 72 - pad), dt_img)
    
    # Bottom-right cursive 'from' and 'Sanghyun & Gagyeong'
    f_cursive_from = ImageFont.truetype("C:/Windows/Fonts/Inkfree.ttf", 32)
    from_img, fpad, fvis_w, _ = render_slanted_hw("from", f_cursive_from, INK_MUTED, slant_deg=9)
    names_img, npad, nvis_w, _ = render_slanted_hw("Sanghyun & Gagyeong", f_hw, INK_CHARCOAL, slant_deg=9)
    
    rx = px + pw
    card.paste(from_img, (rx - fvis_w - fpad - 12, py + ph + 85 - fpad), from_img)
    card.paste(names_img, (rx - nvis_w - npad, py + ph + 130 - npad), names_img)
    return card

# =========================================================================
# 2번: 모던 미니멀 에디토리얼 (Modern Editorial: 중앙 와이드 자간 + 디바이더)
# =========================================================================
def build_style_2_studio(mode="color", photo_w=780):
    card = get_base_paper()
    draw = ImageDraw.Draw(card)
    
    photo, pw, ph = get_studio_photo(photo_w, mode=mode)
    px = (CARD_W - pw) // 2
    py = (CARD_H - ph) // 2 - 80
    
    card.paste(photo, (px, py))
    draw.rectangle((px - 1, py - 1, px + pw, py + ph), outline=BORDER_HAIRLINE, width=1)
    
    # Top-left handwriting date
    f_hw = ImageFont.truetype("C:/Windows/Fonts/Inkfree.ttf", 46)
    dt_img, pad, _, _ = render_slanted_hw("13 Feb, 2027", f_hw, INK_CHARCOAL, slant_deg=9)
    card.paste(dt_img, (px - pad + 2, py - 72 - pad), dt_img)
    
    # Bottom text: Clean modern spaced typography
    font_path = "tools/fonts/GowunDodum-Regular.ttf"
    f_names = ImageFont.truetype(font_path, 34)
    f_sub = ImageFont.truetype(font_path, 24)
    
    def draw_c(y, text, font, fill=INK_CHARCOAL):
        spaced = '  '.join(list(text))
        bbox = draw.textbbox((0, 0), spaced, font=font)
        w = bbox[2] - bbox[0]
        draw.text(((CARD_W - w) // 2, y), spaced, font=font, fill=fill)
        
    start_ty = py + ph + 110
    draw_c(start_ty, "SANGHYUN & GAGYEONG", f_names)
    
    div_w = 280
    draw.line(((CARD_W - div_w) // 2, start_ty + 60, (CARD_W + div_w) // 2, start_ty + 60), fill=BORDER_HAIRLINE, width=1)
    
    draw_c(start_ty + 92, "FEBRUARY 13, 2027   12:10 PM", f_sub, fill=INK_MUTED)
    return card

def make_mockup(card_img, out_path):
    mw, mh = 1600, 2000
    mockup = Image.new('RGB', (mw, mh), (38, 40, 43))
    env_w, env_h = 1040, 1480
    env_x = (mw - env_w) // 2 - 25
    env_y = (mh - env_h) // 2 - 45
    
    shadow = Image.new('RGBA', (mw, mh), (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(shadow)
    sdraw.rectangle((env_x + 25, env_y + 35, env_x + env_w + 25, env_y + env_h + 35), fill=(0, 0, 0, 110))
    shadow = shadow.filter(ImageFilter.GaussianBlur(32))
    mockup.paste(shadow, (0, 0), shadow)
    
    edraw = ImageDraw.Draw(mockup)
    edraw.rectangle((env_x, env_y, env_x + env_w, env_y + env_h), fill=(245, 241, 235))
    
    disp_w = 900
    disp_h = int(card_img.height * disp_w / card_img.width)
    card_scaled = card_img.resize((disp_w, disp_h), Image.Resampling.LANCZOS)
    
    card_x = (mw - disp_w) // 2 + 15
    card_y = (mh - disp_h) // 2 + 35
    
    c_shadow = Image.new('RGBA', (mw, mh), (0, 0, 0, 0))
    csdraw = ImageDraw.Draw(c_shadow)
    csdraw.rectangle((card_x + 18, card_y + 22, card_x + disp_w + 18, card_y + disp_h + 22), fill=(0, 0, 0, 80))
    c_shadow = c_shadow.filter(ImageFilter.GaussianBlur(24))
    mockup.paste(c_shadow, (0, 0), c_shadow)
    
    mockup.paste(card_scaled, (card_x, card_y))
    mockup.save(out_path, quality=96)

if __name__ == '__main__':
    os.makedirs('output/studio_front', exist_ok=True)
    
    # 1. STYLE 1: FRENCH ATELIER
    c1_col = build_style_1_studio(mode="color")
    c1_col.save('output/studio_front/front_style1_french_color_300dpi.png')
    make_mockup(c1_col, 'output/studio_front/mockup_style1_color.jpg')
    
    c1_bw = build_style_1_studio(mode="bw")
    c1_bw.save('output/studio_front/front_style1_french_bw_300dpi.png')
    make_mockup(c1_bw, 'output/studio_front/mockup_style1_bw.jpg')
    
    # 2. STYLE 2: MODERN EDITORIAL
    c2_col = build_style_2_studio(mode="color")
    c2_col.save('output/studio_front/front_style2_editorial_color_300dpi.png')
    make_mockup(c2_col, 'output/studio_front/mockup_style2_color.jpg')
    
    c2_bw = build_style_2_studio(mode="bw")
    c2_bw.save('output/studio_front/front_style2_editorial_bw_300dpi.png')
    make_mockup(c2_bw, 'output/studio_front/mockup_style2_bw.jpg')
    
    # 3. SIDE-BY-SIDE COMPARISON (1번 vs 2번 Color)
    comp_w, comp_h = 1900, 1200
    comp = Image.new('RGB', (comp_w, comp_h), (32, 34, 36))
    h_small = 960
    w_small = int(CARD_W * h_small / CARD_H)
    
    im1 = c1_col.resize((w_small, h_small), Image.Resampling.LANCZOS)
    im2 = c2_col.resize((w_small, h_small), Image.Resampling.LANCZOS)
    
    gap = 120
    total = w_small * 2 + gap
    sx = (comp_w - total) // 2
    sy = (comp_h - h_small) // 2 + 25
    
    comp.paste(im1, (sx, sy))
    comp.paste(im2, (sx + w_small + gap, sy))
    
    cdraw = ImageDraw.Draw(comp)
    f_lbl = ImageFont.truetype('tools/fonts/GowunDodum-Regular.ttf', 26)
    cdraw.text((sx + 60, sy - 55), '1번 프렌치 아틀리에 (컬러)', font=f_lbl, fill=(235, 230, 222))
    cdraw.text((sx + w_small + gap + 50, sy - 55), '2번 모던 미니멀 에디토리얼 (컬러)', font=f_lbl, fill=(235, 230, 222))
    comp.save('output/studio_front/studio_1_vs_2_color.jpg', quality=95)
    
    print('All studio front designs and mockups generated successfully!')

