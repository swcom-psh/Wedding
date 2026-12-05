"""
Generate the paper wedding invitation cards (105mm x 155mm @ 300 DPI)
following the exact new reference layout and typography from the user:
- Above photo: '결혼합니다.' centered horizontally
- Photo: 100% full uncropped framing with subtle 1px hairline border
- Below photo: Left-aligned with photo's left border:
    박상현 그리고 이가경 (handwriting calligraphy + clean connector)
    2027. 2. 13. (SAT) PM 12:10 (classic roman serif)
    원주 빌라드아모르 4층 르블루씨엘홀 (refined modern gothic)
- Generated for:
    1. Photo 1: Outdoor Grass Field Lift (img/gallery/20.jpg) - Color & B&W
    2. Photo 2: Studio White Flower Table (img/wide.jpg) - Color & B&W
"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import os
import numpy as np

CARD_W = 1240  # 105mm at 300 DPI
CARD_H = 1831  # 155mm at 300 DPI

BG_COTTON = (252, 250, 246)
INK_DARK = (36, 33, 31)
INK_DATE = (48, 45, 42)
INK_MUTED = (95, 90, 85)
BORDER_COL = (222, 217, 210)

def get_paper():
    card = Image.new('RGB', (CARD_W, CARD_H), BG_COTTON)
    np.random.seed(42)
    noise = np.random.randint(248, 255, (CARD_H, CARD_W), dtype=np.uint8)
    noise_img = Image.fromarray(noise).convert('RGB')
    return Image.blend(card, noise_img, 0.03)

# -------------------------------------------------------------
# PHOTO 1: Outdoor Grass Field Lift (20.jpg - vertical, zero crop)
# -------------------------------------------------------------
def build_card_grass(date_str="2027. 2. 13. (SAT) PM 12:10", mode="color", top_align="center"):
    card = get_paper()
    draw = ImageDraw.Draw(card)
    
    im = Image.open("img/gallery/20.jpg").convert("RGB")
    # Preserve 100% of the original photo (zero cropping)
    photo_w = 580
    photo_h = int(photo_w * im.height / im.width) # 870px
    px = (CARD_W - photo_w) // 2
    py = 250
    
    photo = im.resize((photo_w, photo_h), Image.Resampling.LANCZOS)
    if mode == "color":
        arr = np.array(photo, dtype=np.float32) / 255.0
        arr = arr * 0.94 + 0.03
        arr = np.power(arr, 0.96)
        photo = Image.fromarray(np.clip(arr * 255.0, 0, 255).astype(np.uint8))
        photo = ImageEnhance.Contrast(photo).enhance(1.05)
    else:
        bw = ImageEnhance.Color(photo).enhance(0.0)
        photo = ImageEnhance.Contrast(bw).enhance(1.10)
        
    card.paste(photo, (px, py))
    draw.rectangle((px - 1, py - 1, px + photo_w, py + photo_h), outline=BORDER_COL, width=1)
    
    # 1. Above photo: '결혼합니다.'
    f_top = ImageFont.truetype("tools/fonts/GowunDodum-Regular.ttf", 26)
    top_text = "결혼합니다."
    bb = draw.textbbox((0, 0), top_text, font=f_top)
    tw = bb[2] - bb[0]
    
    if top_align == "center":
        tx = (CARD_W - tw) // 2
    else:
        tx = px + photo_w - tw
    draw.text((tx, py - 65), top_text, font=f_top, fill=INK_DARK)
    
    # 2. Below photo: Left-aligned with px (like the reference!)
    ty = py + photo_h + 80
    
    # Names Line: 박상현 (Handwriting)  그리고 (Gowun Dodum)  이가경 (Handwriting)
    f_hw = ImageFont.truetype("tools/fonts/pinterest/KyoboHand2022.ttf", 46)
    f_and = ImageFont.truetype("tools/fonts/GowunDodum-Regular.ttf", 22)
    
    draw.text((px, ty), "박상현", font=f_hw, fill=INK_DARK)
    bb_n1 = draw.textbbox((0, 0), "박상현", font=f_hw)
    w_n1 = bb_n1[2] - bb_n1[0]
    
    and_x = px + w_n1 + 18
    draw.text((and_x, ty + 14), "그리고", font=f_and, fill=INK_MUTED)
    bb_and = draw.textbbox((0, 0), "그리고", font=f_and)
    w_and = bb_and[2] - bb_and[0]
    
    n2_x = and_x + w_and + 18
    draw.text((n2_x, ty), "이가경", font=f_hw, fill=INK_DARK)
    
    # Date & Venue Lines (Serif & Gowun Dodum, Left-aligned with px)
    f_date = ImageFont.truetype("C:/Windows/Fonts/georgia.ttf", 26)
    f_venue = ImageFont.truetype("tools/fonts/GowunDodum-Regular.ttf", 24)
    
    draw.text((px, ty + 82), date_str, font=f_date, fill=INK_DATE)
    draw.text((px, ty + 126), "원주 빌라드아모르 4층 르블루씨엘홀", font=f_venue, fill=INK_DARK)
    
    return card

# -------------------------------------------------------------
# PHOTO 2: Studio White Flower Table (wide.jpg - horizontal, zero crop)
# -------------------------------------------------------------
def build_card_studio(date_str="2027. 2. 13. (SAT) PM 12:10", mode="color", top_align="center"):
    card = get_paper()
    draw = ImageDraw.Draw(card)
    
    im = Image.open("img/wide.jpg").convert("RGB")
    # Preserve 100% of the original photo (zero cropping)
    photo_w = 750
    photo_h = int(photo_w * im.height / im.width) # 500px
    px = (CARD_W - photo_w) // 2
    py = 425
    
    photo = im.resize((photo_w, photo_h), Image.Resampling.LANCZOS)
    if mode == "color":
        arr = np.array(photo, dtype=np.float32) / 255.0
        arr = arr * 0.94 + 0.03
        arr = np.power(arr, 0.96)
        photo = Image.fromarray(np.clip(arr * 255.0, 0, 255).astype(np.uint8))
        photo = ImageEnhance.Contrast(photo).enhance(1.04)
    else:
        bw = ImageEnhance.Color(photo).enhance(0.0)
        photo = ImageEnhance.Contrast(bw).enhance(1.10)
        
    card.paste(photo, (px, py))
    draw.rectangle((px - 1, py - 1, px + photo_w, py + photo_h), outline=BORDER_COL, width=1)
    
    # 1. Above photo: '결혼합니다.'
    f_top = ImageFont.truetype("tools/fonts/GowunDodum-Regular.ttf", 26)
    top_text = "결혼합니다."
    bb = draw.textbbox((0, 0), top_text, font=f_top)
    tw = bb[2] - bb[0]
    
    if top_align == "center":
        tx = (CARD_W - tw) // 2
    else:
        tx = px + photo_w - tw
    draw.text((tx, py - 65), top_text, font=f_top, fill=INK_DARK)
    
    # 2. Below photo: Left-aligned with px
    ty = py + photo_h + 85
    
    f_hw = ImageFont.truetype("tools/fonts/pinterest/KyoboHand2022.ttf", 46)
    f_and = ImageFont.truetype("tools/fonts/GowunDodum-Regular.ttf", 22)
    
    draw.text((px, ty), "박상현", font=f_hw, fill=INK_DARK)
    bb_n1 = draw.textbbox((0, 0), "박상현", font=f_hw)
    w_n1 = bb_n1[2] - bb_n1[0]
    
    and_x = px + w_n1 + 18
    draw.text((and_x, ty + 14), "그리고", font=f_and, fill=INK_MUTED)
    bb_and = draw.textbbox((0, 0), "그리고", font=f_and)
    w_and = bb_and[2] - bb_and[0]
    
    n2_x = and_x + w_and + 18
    draw.text((n2_x, ty), "이가경", font=f_hw, fill=INK_DARK)
    
    f_date = ImageFont.truetype("C:/Windows/Fonts/georgia.ttf", 26)
    f_venue = ImageFont.truetype("tools/fonts/GowunDodum-Regular.ttf", 24)
    
    draw.text((px, ty + 82), date_str, font=f_date, fill=INK_DATE)
    draw.text((px, ty + 126), "원주 빌라드아모르 4층 르블루씨엘홀", font=f_venue, fill=INK_DARK)
    
    return card

def make_mockup(card_img, out_path):
    mw, mh = 1600, 2000
    # Clean warm dark charcoal studio background
    mockup = Image.new('RGB', (mw, mh), (36, 38, 41))
    
    # Envelope behind card
    env_w, env_h = 1040, 1480
    env_x = (mw - env_w) // 2 - 25
    env_y = (mh - env_h) // 2 - 40
    
    shadow = Image.new('RGBA', (mw, mh), (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(shadow)
    sdraw.rectangle((env_x + 25, env_y + 35, env_x + env_w + 25, env_y + env_h + 35), fill=(0, 0, 0, 100))
    shadow = shadow.filter(ImageFilter.GaussianBlur(32))
    mockup.paste(shadow, (0, 0), shadow)
    
    edraw = ImageDraw.Draw(mockup)
    edraw.rectangle((env_x, env_y, env_x + env_w, env_y + env_h), fill=(245, 241, 235))
    
    # Card slightly offset on top of envelope
    disp_w = 900
    disp_h = int(card_img.height * disp_w / card_img.width)
    card_scaled = card_img.resize((disp_w, disp_h), Image.Resampling.LANCZOS)
    
    card_x = (mw - disp_w) // 2 + 15
    card_y = (mh - disp_h) // 2 + 35
    
    c_shadow = Image.new('RGBA', (mw, mh), (0, 0, 0, 0))
    csdraw = ImageDraw.Draw(c_shadow)
    csdraw.rectangle((card_x + 16, card_y + 20, card_x + disp_w + 16, card_y + disp_h + 20), fill=(0, 0, 0, 75))
    c_shadow = c_shadow.filter(ImageFilter.GaussianBlur(24))
    mockup.paste(c_shadow, (0, 0), c_shadow)
    
    mockup.paste(card_scaled, (card_x, card_y))
    mockup.save(out_path, quality=96)

if __name__ == '__main__':
    out_dir = 'output/paper_cards'
    os.makedirs(out_dir, exist_ok=True)
    
    # 1. Photo 1: Grass Field (Color & BW)
    print("Building Photo 1 (Grass Field)...")
    c_grass_color = build_card_grass(mode="color")
    c_grass_color.save(f'{out_dir}/front_grass_field_color_300dpi.png')
    make_mockup(c_grass_color, f'{out_dir}/mockup_grass_field_color.jpg')
    
    c_grass_bw = build_card_grass(mode="bw")
    c_grass_bw.save(f'{out_dir}/front_grass_field_bw_300dpi.png')
    make_mockup(c_grass_bw, f'{out_dir}/mockup_grass_field_bw.jpg')
    
    # 2. Photo 2: Studio Table (Color & BW)
    print("Building Photo 2 (Studio Table)...")
    c_studio_color = build_card_studio(mode="color")
    c_studio_color.save(f'{out_dir}/front_studio_table_color_300dpi.png')
    make_mockup(c_studio_color, f'{out_dir}/mockup_studio_table_color.jpg')
    
    c_studio_bw = build_card_studio(mode="bw")
    c_studio_bw.save(f'{out_dir}/front_studio_table_bw_300dpi.png')
    make_mockup(c_studio_bw, f'{out_dir}/mockup_studio_table_bw.jpg')
    
    # 3. Side-by-side comparison board (Grass vs Studio - Color)
    print("Building side-by-side comparison board...")
    comp_w, comp_h = 1920, 1200
    comp = Image.new('RGB', (comp_w, comp_h), (28, 30, 32))
    h_small = 960
    w_small = int(CARD_W * h_small / CARD_H)
    
    im1 = c_grass_color.resize((w_small, h_small), Image.Resampling.LANCZOS)
    im2 = c_studio_color.resize((w_small, h_small), Image.Resampling.LANCZOS)
    
    gap = 140
    total = w_small * 2 + gap
    sx = (comp_w - total) // 2
    sy = (comp_h - h_small) // 2 + 25
    
    comp.paste(im1, (sx, sy))
    comp.paste(im2, (sx + w_small + gap, sy))
    
    cdraw = ImageDraw.Draw(comp)
    f_lbl = ImageFont.truetype('tools/fonts/GowunDodum-Regular.ttf', 26)
    cdraw.text((sx + 50, sy - 55), '1번 잔디밭 야외 컷 (컬러 버전)', font=f_lbl, fill=(240, 236, 230))
    cdraw.text((sx + w_small + gap + 40, sy - 55), '2번 스튜디오 생화 테이블 컷 (컬러 버전)', font=f_lbl, fill=(240, 236, 230))
    comp.save(f'{out_dir}/comparison_both_photos_new_layout.jpg', quality=95)
    
    # 4. 4-Up Grid: Color & BW for both photos
    comp4_w, comp4_h = 2400, 1600
    comp4 = Image.new('RGB', (comp4_w, comp4_h), (24, 26, 28))
    h4 = 660
    w4 = int(CARD_W * h4 / CARD_H)
    
    im_g_c = c_grass_color.resize((w4, h4), Image.Resampling.LANCZOS)
    im_g_bw = c_grass_bw.resize((w4, h4), Image.Resampling.LANCZOS)
    im_s_c = c_studio_color.resize((w4, h4), Image.Resampling.LANCZOS)
    im_s_bw = c_studio_bw.resize((w4, h4), Image.Resampling.LANCZOS)
    
    gap_x = 80
    total_w4 = w4 * 4 + gap_x * 3
    start_x4 = (comp4_w - total_w4) // 2
    start_y4 = (comp4_h - h4) // 2 + 30
    
    cards4 = [
        (im_g_c, '1. 야외 잔디밭 (컬러)'),
        (im_g_bw, '2. 야외 잔디밭 (흑백)'),
        (im_s_c, '3. 스튜디오 생화 (컬러)'),
        (im_s_bw, '4. 스튜디오 생화 (흑백)')
    ]
    
    c4draw = ImageDraw.Draw(comp4)
    f_title = ImageFont.truetype('tools/fonts/GowunDodum-Regular.ttf', 32)
    c4draw.text(((comp4_w - 600) // 2, 70), '새 레이아웃 4가지 버전 한눈에 비교', font=f_title, fill=(245, 240, 235))
    
    for idx, (img_item, label) in enumerate(cards4):
        cx = start_x4 + idx * (w4 + gap_x)
        comp4.paste(img_item, (cx, start_y4))
        bb = c4draw.textbbox((0, 0), label, font=f_lbl)
        lw = bb[2] - bb[0]
        c4draw.text((cx + (w4 - lw) // 2, start_y4 - 45), label, font=f_lbl, fill=(225, 220, 212))
        
    comp4.save(f'{out_dir}/comparison_all_4_versions.jpg', quality=95)
    print("All cards and comparisons generated successfully!")
