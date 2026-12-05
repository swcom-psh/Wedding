"""
Build high-resolution 300 DPI print-ready paper wedding invitation cards (105mm x 155mm)
and realistic Pinterest mockups.
Updated with user's selected photo (Okinawa street 02.jpg) in full color and bride name: Gagyeong.
"""
import os
import random
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
import qrcode

CARD_W = 1240  # 105mm at 300 DPI
CARD_H = 1831  # 155mm at 300 DPI

# Colors
BG_WARM = (250, 248, 244)     # Off-white warm fine paper
BG_CREAM = (247, 244, 238)    # Slightly creamier
INK_DARK = (40, 38, 36)       # Soft warm charcoal black
INK_MED = (85, 80, 76)        # Charcoal gray
INK_LIGHT = (145, 140, 134)   # Subtle gray
BORDER_COL = (222, 218, 212)  # Warm paper edge / subtle line

FONT_PINTEREST = "tools/fonts/pinterest"
FONT_TOOLS = "tools/fonts"
WIN_FONTS = "C:/Windows/Fonts"

def get_font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except Exception as e:
        print(f"Failed loading {path}: {e}")
        return ImageFont.load_default()

def draw_centered_text(draw, text, y, font, fill=INK_DARK, card_w=CARD_W, letter_spacing=0):
    if letter_spacing == 0:
        bbox = draw.textbbox((0, 0), text, font=font)
        tw = bbox[2] - bbox[0]
        x = (card_w - tw) // 2
        draw.text((x, y), text, font=font, fill=fill)
    else:
        widths = []
        for ch in text:
            bb = draw.textbbox((0, 0), ch, font=font)
            widths.append(bb[2] - bb[0])
        total_w = sum(widths) + letter_spacing * (len(text) - 1)
        cur_x = (card_w - total_w) // 2
        for i, ch in enumerate(text):
            draw.text((cur_x, y), ch, font=font, fill=fill)
            cur_x += widths[i] + letter_spacing

def make_paper_texture(w, h, base_color=BG_WARM):
    base = Image.new("RGB", (w, h), base_color)
    noise = Image.new("L", (w // 2, h // 2))
    noise_data = [random.randint(120, 136) for _ in range((w // 2) * (h // 2))]
    noise.putdata(noise_data)
    noise = noise.resize((w, h), Image.Resampling.BILINEAR)
    
    grain = Image.merge("RGB", (noise, noise, noise))
    return Image.blend(base, grain, 0.035)

def process_photo(photo_path, target_w, target_h, mode="color", top_crop_y=50):
    im = Image.open(photo_path).convert("RGB")
    # Custom precision crop for 02.jpg to keep Japanese tavern curtain + full couple height
    tgt_ratio = target_w / target_h
    crop_h = int(im.width / tgt_ratio)
    if top_crop_y + crop_h > im.height:
        top_crop_y = im.height - crop_h
    im_cropped = im.crop((0, top_crop_y, im.width, top_crop_y + crop_h))
    im_resized = im_cropped.resize((target_w, target_h), Image.Resampling.LANCZOS)
    
    if mode == "color":
        # Natural warm film color with subtle analog vibrance
        enh = ImageEnhance.Contrast(im_resized)
        im_out = enh.enhance(1.04)
        enh = ImageEnhance.Color(im_out)
        im_out = enh.enhance(1.02)
        return im_out
    elif mode == "warm":
        enh = ImageEnhance.Color(im_resized)
        im_out = enh.enhance(0.95)
        enh = ImageEnhance.Contrast(im_out)
        im_out = enh.enhance(1.06)
        r, g, b = im_out.split()
        r = r.point(lambda p: min(255, int(p * 1.02 + 3)))
        b = b.point(lambda p: max(0, int(p * 0.97 - 2)))
        return Image.merge("RGB", (r, g, b))
    elif mode == "bw":
        gray = im_resized.convert("L")
        enh = ImageEnhance.Contrast(gray)
        gray = enh.enhance(1.15)
        r = gray.point(lambda p: min(255, int(p * 1.02 + 3)))
        g = gray.point(lambda p: min(255, int(p * 1.00 + 1)))
        b = gray.point(lambda p: min(255, int(p * 0.96)))
        return Image.merge("RGB", (r, g, b))
    return im_resized

def draw_monogram_badge(draw, cx, cy, radius_x=68, radius_y=94):
    bbox_outer = (cx - radius_x, cy - radius_y, cx + radius_x, cy + radius_y)
    bbox_inner = (cx - radius_x + 5, cy - radius_y + 5, cx + radius_x - 5, cy + radius_y - 5)
    draw.ellipse(bbox_outer, outline=INK_LIGHT, width=2)
    draw.ellipse(bbox_inner, outline=BORDER_COL, width=1)
    
    f_mono = get_font(f"{WIN_FONTS}/georgia.ttf", 46)
    f_amp = get_font(f"{WIN_FONTS}/georgiai.ttf", 26)
    
    draw.text((cx - 36, cy - 28), "S", font=f_mono, fill=INK_DARK)
    draw.text((cx - 7, cy - 18), "&", font=f_amp, fill=INK_LIGHT)
    draw.text((cx + 12, cy - 28), "G", font=f_mono, fill=INK_DARK)

# -------------------------------------------------------------
# FRONT DESIGN - TYPE B (pie.co.kr Editorial Style, Color Photo)
# -------------------------------------------------------------
def build_front_type_b(photo_path="img/gallery/02.jpg", photo_mode="color"):
    card = make_paper_texture(CARD_W, CARD_H)
    draw = ImageDraw.Draw(card)
    
    # 1. Top Subtitle
    f_top = get_font(f"{WIN_FONTS}/georgia.ttf", 22)
    draw_centered_text(draw, "OUR WEDDING DAY", 195, f_top, fill=INK_MED, letter_spacing=7)
    
    # 2. Vertical Photo in center
    photo_w, photo_h = 560, 780
    px = (CARD_W - photo_w) // 2
    py = 285
    
    photo = process_photo(photo_path, photo_w, photo_h, mode=photo_mode, top_crop_y=45)
    card.paste(photo, (px, py))
    draw.rectangle((px - 1, py - 1, px + photo_w, py + photo_h), outline=BORDER_COL, width=1)
    
    # 3. Names below photo (SANGHYUN & GAGYEONG)
    f_name = get_font(f"{WIN_FONTS}/georgia.ttf", 36)
    names_y = py + photo_h + 90
    draw_centered_text(draw, "PARK SANGHYUN", names_y, f_name, fill=INK_DARK, letter_spacing=4)
    draw_centered_text(draw, "LEE GAGYEONG", names_y + 48, f_name, fill=INK_DARK, letter_spacing=4)
    
    # 4. Date & Time
    f_date = get_font(f"{WIN_FONTS}/georgia.ttf", 25)
    f_venue = get_font(f"{WIN_FONTS}/georgia.ttf", 23)
    draw_centered_text(draw, "February 13, 2027  Sat  12:10 PM", names_y + 130, f_date, fill=INK_MED, letter_spacing=1)
    draw_centered_text(draw, "Villa de Amor Wonju, Le Bleu Ciel Hall", names_y + 172, f_venue, fill=INK_LIGHT, letter_spacing=1)
    
    return card

# -------------------------------------------------------------
# FRONT DESIGN - TYPE A (eer studio Monogram Style, Color Photo)
# -------------------------------------------------------------
def build_front_type_a(photo_path="img/gallery/02.jpg", photo_mode="color"):
    card = make_paper_texture(CARD_W, CARD_H)
    draw = ImageDraw.Draw(card)
    
    photo_w, photo_h = 560, 760
    px = (CARD_W - photo_w) // 2
    py = 220
    
    photo = process_photo(photo_path, photo_w, photo_h, mode=photo_mode, top_crop_y=45)
    card.paste(photo, (px, py))
    draw.rectangle((px - 1, py - 1, px + photo_w, py + photo_h), outline=BORDER_COL, width=1)
    
    mono_cy = py + photo_h + 170
    draw_monogram_badge(draw, CARD_W // 2, mono_cy)
    
    f_date = get_font(f"{WIN_FONTS}/georgia.ttf", 24)
    draw.text((CARD_W // 2 - 190, mono_cy - 12), "2027", font=f_date, fill=INK_MED)
    draw.line((CARD_W // 2 - 120, mono_cy, CARD_W // 2 - 85, mono_cy), fill=BORDER_COL, width=1)
    draw.line((CARD_W // 2 + 85, mono_cy, CARD_W // 2 + 120, mono_cy), fill=BORDER_COL, width=1)
    draw.text((CARD_W // 2 + 135, mono_cy - 12), "02.13", font=f_date, fill=INK_MED)
    
    f_names = get_font(f"{WIN_FONTS}/georgia.ttf", 30)
    f_italic = get_font(f"{WIN_FONTS}/georgiai.ttf", 22)
    
    names_y = mono_cy + 135
    bbox_groom = draw.textbbox((0, 0), "Sanghyun", font=f_names)
    gw = bbox_groom[2] - bbox_groom[0]
    bbox_mid = draw.textbbox((0, 0), "The marriage of", font=f_italic)
    mw = bbox_mid[2] - bbox_mid[0]
    bbox_bride = draw.textbbox((0, 0), "Gagyeong", font=f_names)
    bw = bbox_bride[2] - bbox_bride[0]
    
    center_x = CARD_W // 2
    draw.text((center_x - mw // 2, names_y + 4), "The marriage of", font=f_italic, fill=INK_LIGHT)
    draw.text((center_x - mw // 2 - gw - 35, names_y), "Sanghyun", font=f_names, fill=INK_DARK)
    draw.text((center_x + mw // 2 + 35, names_y), "Gagyeong", font=f_names, fill=INK_DARK)
    
    f_quote = get_font(f"{WIN_FONTS}/georgiai.ttf", 23)
    draw_centered_text(draw, "It would be an honor if you could come", names_y + 60, f_quote, fill=INK_MED)
    draw_centered_text(draw, "and celebrate our wedding.", names_y + 92, f_quote, fill=INK_MED)
    
    return card

# -------------------------------------------------------------
# BACK DESIGN (Gowun Batang / Kyobo Handwriting)
# -------------------------------------------------------------
def build_back(font_choice="gowun"):
    card = make_paper_texture(CARD_W, CARD_H)
    draw = ImageDraw.Draw(card)
    
    if font_choice == "gowun":
        f_title = get_font(f"{FONT_TOOLS}/GowunBatang-Regular.ttf", 38)
        f_body = get_font(f"{FONT_TOOLS}/GowunBatang-Regular.ttf", 27)
        f_parents = get_font(f"{FONT_TOOLS}/GowunBatang-Regular.ttf", 28)
        f_info = get_font(f"{FONT_TOOLS}/GowunBatang-Regular.ttf", 26)
        f_small = get_font(f"{FONT_TOOLS}/GowunBatang-Regular.ttf", 20)
    else:
        f_title = get_font(f"{FONT_PINTEREST}/KyoboHand2022.ttf", 44)
        f_body = get_font(f"{FONT_PINTEREST}/KyoboHand2022.ttf", 32)
        f_parents = get_font(f"{FONT_PINTEREST}/KyoboHand2022.ttf", 32)
        f_info = get_font(f"{FONT_PINTEREST}/KyoboHand2022.ttf", 30)
        f_small = get_font(f"{FONT_PINTEREST}/KyoboHand2022.ttf", 24)
        
    f_roman_date = get_font(f"{WIN_FONTS}/georgia.ttf", 21)
    
    # 1. Header
    draw_centered_text(draw, "상현 그리고 가경", 200, f_title, fill=INK_DARK, letter_spacing=4)
    draw_centered_text(draw, "결혼합니다.", 255, f_title, fill=INK_DARK, letter_spacing=4)
    
    draw.line((CARD_W // 2 - 25, 335, CARD_W // 2 + 25, 335), fill=BORDER_COL, width=1)
    
    # 2. Invitation Poem / Body
    lines = [
        "처음 한눈에 반했던 순간부터",
        "그동안 쌓아왔던 기억과 추억들",
        "그리고 앞으로 그려나갈 미래까지",
        "평생을 친구이자 부부, 그리고 가족으로",
        "함께 걸어가고자 합니다."
    ]
    cur_y = 405
    for l in lines:
        draw_centered_text(draw, l, cur_y, f_body, fill=INK_DARK, letter_spacing=1)
        cur_y += 46
        
    cur_y += 32
    draw_centered_text(draw, "사랑하는 사람과 평생을 약속하는 시작의 날,", cur_y, f_body, fill=INK_DARK, letter_spacing=1)
    cur_y += 46
    draw_centered_text(draw, "귀한 걸음으로 함께해 주시어 축복해 주세요.", cur_y, f_body, fill=INK_DARK, letter_spacing=1)
    
    cur_y += 85
    draw.line((CARD_W // 2 - 40, cur_y, CARD_W // 2 + 40, cur_y), fill=BORDER_COL, width=1)
    
    # 3. Parents Section
    cur_y += 55
    p_groom = "박금용 · 손선미 의 장남   상현"
    p_bride = "이종봉 · 문태숙 의 장녀   가경"
    draw_centered_text(draw, p_groom, cur_y, f_parents, fill=INK_DARK, letter_spacing=2)
    cur_y += 46
    draw_centered_text(draw, p_bride, cur_y, f_parents, fill=INK_DARK, letter_spacing=2)
    
    # 4. Ceremony Date & Venue
    cur_y += 85
    draw_centered_text(draw, "2027년 2월 13일 토요일 오후 12시 10분", cur_y, f_info, fill=INK_DARK, letter_spacing=2)
    cur_y += 44
    draw_centered_text(draw, "원주 빌라드아모르 르블루씨엘홀", cur_y, f_info, fill=INK_DARK, letter_spacing=2)
    cur_y += 38
    draw_centered_text(draw, "강원특별자치도 원주시 견훤로 37", cur_y, f_small, fill=INK_MED, letter_spacing=1)
    
    # 5. QR Code Section (Bottom)
    qr_im = Image.open("img/qr_mobile.png").convert("RGBA")
    qr_size = 135
    qr_im = qr_im.resize((qr_size, qr_size), Image.Resampling.LANCZOS)
    
    qr_x = 220
    qr_y = 1430
    card.paste(qr_im, (qr_x, qr_y), qr_im)
    
    t_y = qr_y + 35
    f_qr = get_font(f"{FONT_TOOLS}/GowunBatang-Regular.ttf", 22) if font_choice=="gowun" else get_font(f"{FONT_PINTEREST}/KyoboHand2022.ttf", 25)
    f_qr_sub = get_font(f"{FONT_TOOLS}/GowunBatang-Regular.ttf", 19) if font_choice=="gowun" else get_font(f"{FONT_PINTEREST}/KyoboHand2022.ttf", 22)
    draw.text((qr_x + qr_size + 30, t_y), "휴대폰 카메라로 QR코드를 스캔하시면", font=f_qr, fill=INK_MED)
    draw.text((qr_x + qr_size + 30, t_y + 36), "모바일 청첩장(오시는 길 및 안내)으로 연결됩니다.", font=f_qr_sub, fill=INK_LIGHT)
    
    draw_centered_text(draw, "SANGHYUN & GAGYEONG", 1680, f_roman_date, fill=BORDER_COL, letter_spacing=4)
    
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
    
    # Soft natural studio shadow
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
    f_spec = get_font(f"{FONT_TOOLS}/GowunBatang-Regular.ttf", 26)
    
    mdraw.text((fx, fy - 65), "FRONT (앞면)", font=f_spec, fill=INK_MED)
    mdraw.text((bx, by - 65), "BACK (뒷면)", font=f_spec, fill=INK_MED)
    
    f_foot = get_font(f"{FONT_TOOLS}/GowunBatang-Regular.ttf", 24)
    caption = "규격 : 105mm × 155mm (110mm × 160mm 봉투 맞춤 엽서형 1장)"
    bbox = mdraw.textbbox((0, 0), caption, font=f_foot)
    cw = bbox[2] - bbox[0]
    mdraw.text(((mw - cw) // 2, mh - 90), caption, font=f_foot, fill=INK_LIGHT)
    
    return mockup

if __name__ == "__main__":
    os.makedirs("output/paper_cards", exist_ok=True)
    
    print("1. Generating Front - Type B (pie.co.kr Editorial, COLOR Photo 02)...")
    front_b_color = build_front_type_b(photo_path="img/gallery/02.jpg", photo_mode="color")
    front_b_color.save("output/paper_cards/front_type_b_color_300dpi.png")
    
    print("2. Generating Front - Type A (eer studio Monogram, COLOR Photo 02)...")
    front_a_color = build_front_type_a(photo_path="img/gallery/02.jpg", photo_mode="color")
    front_a_color.save("output/paper_cards/front_type_a_color_300dpi.png")
    
    print("3. Generating Back (Gowun Batang)...")
    back_gowun = build_back(font_choice="gowun")
    back_gowun.save("output/paper_cards/back_gowun_300dpi.png")
    
    print("4. Generating Back (Kyobo Handwriting)...")
    back_kyobo = build_back(font_choice="kyobo")
    back_kyobo.save("output/paper_cards/back_kyobo_300dpi.png")
    
    print("5. Creating Pinterest Mockup 1 (Editorial Type B, COLOR + Gowun Back)...")
    mockup1 = make_mockup(front_b_color, back_gowun)
    mockup1.save("output/paper_cards/mockup_editorial_color.jpg", quality=96)
    
    print("6. Creating Pinterest Mockup 2 (Monogram Type A, COLOR + Kyobo Back)...")
    mockup2 = make_mockup(front_a_color, back_kyobo)
    mockup2.save("output/paper_cards/mockup_monogram_color.jpg", quality=96)
    
    print("All paper card designs updated with color photo and Gagyeong name!")
