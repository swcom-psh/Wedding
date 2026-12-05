"""
Update build_new_back_card.py to use the user's requested Heart-shaped QR code:
- Center working QR code
- Surrounding area filled with QR-code-like modules forming a heart silhouette
- Tested and verified on the full 1240 x 1831 300 DPI card
"""
import os
import math
import random
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import qrcode

CARD_W = 1240  # 105mm at 300 DPI
CARD_H = 1831  # 155mm at 300 DPI

# Color Palette (Warm Pinterest Cotton Paper Aesthetic)
BG_WARM = (250, 248, 244)
INK_DARK = (45, 42, 40)
INK_MED = (90, 85, 80)
INK_LIGHT = (140, 134, 128)
BORDER_COL = (220, 215, 208)

def make_paper_texture(w, h, base_color=BG_WARM):
    base = Image.new("RGB", (w, h), base_color)
    noise = Image.new("L", (w // 2, h // 2))
    noise_data = [random.randint(123, 133) for _ in range((w // 2) * (h // 2))]
    noise.putdata(noise_data)
    noise = noise.resize((w, h), Image.Resampling.BILINEAR)
    grain = Image.merge("RGB", (noise, noise, noise))
    return Image.blend(base, grain, 0.025)

def build_user_requested_heart_qr(target_width=340, mode="diamond"):
    """
    Heart silhouette filled with QR code patterns, containing working QR code in center
    """
    url = "https://swcom-psh.github.io/Wedding/"
    module_size = 6
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=module_size,
        border=0
    )
    qr.add_data(url)
    qr.make(fit=True)
    matrix = qr.get_matrix()
    
    qr_img = qr.make_image(fill_color=INK_DARK, back_color=(255, 255, 255)).convert("RGBA")
    qw, qh = qr_img.size
    
    cw, ch = 640, 640
    cx = cw // 2
    cy = int(ch * 0.46)
    scale = 17.5
    
    # Heart curve points
    pts = []
    for deg in range(360):
        t = math.radians(deg)
        x = 16 * (math.sin(t) ** 3)
        y = -(13 * math.cos(t) - 5 * math.cos(2*t) - 2 * math.cos(3*t) - math.cos(4*t))
        pts.append((cx + x * scale, cy + y * scale))
        
    mask = Image.new("L", (cw, ch), 0)
    draw_m = ImageDraw.Draw(mask)
    draw_m.polygon(pts, fill=255)
    
    canvas = Image.new("RGBA", (cw, ch), (255, 255, 255, 255))
    draw_c = ImageDraw.Draw(canvas)
    
    cleft_y = int(cy - 5.5 * scale)
    
    if mode == "diamond":
        qr_rot = qr_img.rotate(45, resample=Image.Resampling.BICUBIC, expand=True, fillcolor=(255, 255, 255, 0))
        rw, rh = qr_rot.size
        core_cy = cleft_y + 14 + rh // 2
        
        # Populate outer modules
        random.seed(999)
        grid_w = cw // module_size + 1
        grid_h = ch // module_size + 1
        grid = np.zeros((grid_h, grid_w), dtype=bool)
        for gy in range(grid_h):
            for gx in range(grid_w):
                if random.random() < 0.44:
                    grid[gy, gx] = True
                    if random.random() < 0.35 and gx + 1 < grid_w:
                        grid[gy, gx + 1] = True
                    if random.random() < 0.25 and gy + 1 < grid_h:
                        grid[gy + 1, gx] = True
                        
        for gy in range(grid_h):
            for gx in range(grid_w):
                if grid[gy, gx]:
                    x0 = gx * module_size
                    y0 = gy * module_size
                    pt = (x0 + module_size // 2, y0 + module_size // 2)
                    if 0 <= pt[0] < cw and 0 <= pt[1] < ch and mask.getpixel(pt) > 128:
                        draw_c.rectangle((x0, y0, x0 + module_size - 1, y0 + module_size - 1), fill=(*INK_DARK, 255))
                        
        # Quiet zone diamond
        qz_px = int(module_size * 1.2)
        d_half_w = rw // 2 + qz_px
        d_half_h = rh // 2 + qz_px
        d_pts = [
            (cx, core_cy - d_half_h),
            (cx + d_half_w, core_cy),
            (cx, core_cy + d_half_h),
            (cx - d_half_w, core_cy)
        ]
        draw_c.polygon(d_pts, fill=(255, 255, 255, 255))
        draw_c.polygon(d_pts, outline=(225, 220, 214, 255), width=1)
        canvas.paste(qr_rot, (cx - rw // 2, core_cy - rh // 2), qr_rot)
        
    else: # upright mode
        core_y = cleft_y + 16
        core_x = cx - qw // 2
        qz_px = int(module_size * 1.2)
        rect = (core_x - qz_px, core_y - qz_px, core_x + qw + qz_px, core_y + qh + qz_px)
        
        random.seed(888)
        grid_w = cw // module_size + 1
        grid_h = ch // module_size + 1
        grid = np.zeros((grid_h, grid_w), dtype=bool)
        for gy in range(grid_h):
            for gx in range(grid_w):
                if random.random() < 0.44:
                    grid[gy, gx] = True
                    if random.random() < 0.35 and gx + 1 < grid_w:
                        grid[gy, gx + 1] = True
                        
        for gy in range(grid_h):
            for gx in range(grid_w):
                if grid[gy, gx]:
                    x0 = gx * module_size
                    y0 = gy * module_size
                    pt = (x0 + module_size // 2, y0 + module_size // 2)
                    if 0 <= pt[0] < cw and 0 <= pt[1] < ch and mask.getpixel(pt) > 128:
                        if not (rect[0] <= pt[0] <= rect[2] and rect[1] <= pt[1] <= rect[3]):
                            draw_c.rectangle((x0, y0, x0 + module_size - 1, y0 + module_size - 1), fill=(*INK_DARK, 255))
                            
        draw_c.rectangle(rect, fill=(255, 255, 255, 255))
        draw_c.rectangle(rect, outline=(225, 220, 214, 255), width=1)
        canvas.paste(qr_img, (core_x, core_y))
        
    # Composite onto warm paper
    paper = Image.new("RGBA", (cw, ch), (250, 248, 244, 255))
    final = Image.composite(canvas, paper, mask)
    fdraw = ImageDraw.Draw(final)
    fdraw.polygon(pts, outline=(*INK_DARK, 255), width=2)
    
    pts_arr = np.array(pts)
    min_x, min_y = int(pts_arr[:, 0].min()) - 4, int(pts_arr[:, 1].min()) - 4
    max_x, max_y = int(pts_arr[:, 0].max()) + 4, int(pts_arr[:, 1].max()) + 4
    cropped = final.crop((min_x, min_y, max_x, max_y))
    
    ratio = target_width / cropped.width
    out_h = int(cropped.height * ratio)
    resized = cropped.resize((target_width, out_h), Image.Resampling.LANCZOS)
    return resized

def draw_centered_text(draw, y, text, font, fill=INK_DARK):
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    x = (CARD_W - tw) // 2
    draw.text((x, y), text, font=font, fill=fill)
    th = bbox[3] - bbox[1]
    return y + th

def build_new_back_card(font_family="gowun_batang", qr_mode="diamond", greeting_type="couple"):
    card = make_paper_texture(CARD_W, CARD_H)
    draw = ImageDraw.Draw(card)
    
    # Fonts
    if font_family == "gowun_batang":
        f_path = "tools/fonts/GowunBatang-Regular.ttf"
    elif font_family == "gowun_dodum":
        f_path = "tools/fonts/GowunDodum-Regular.ttf"
    elif font_family == "maru_buri":
        f_path = "tools/fonts/pinterest/MaruBuri-Regular.ttf"
    else:
        f_path = "tools/fonts/GowunBatang-Regular.ttf"
        
    f_greeting = ImageFont.truetype(f_path, 27)
    f_greeting_bold = ImageFont.truetype(f_path, 28)
    f_parents_lbl = ImageFont.truetype(f_path, 25)
    f_qr_caption = ImageFont.truetype(f_path, 21)
    
    f_venue_date = ImageFont.truetype(f_path, 32)
    f_venue_hall = ImageFont.truetype(f_path, 28)
    f_venue_addr = ImageFont.truetype(f_path, 24)
    
    f_trans_lbl = ImageFont.truetype(f_path, 22)
    f_trans_val = ImageFont.truetype(f_path, 22)
    f_footer_eng = ImageFont.truetype("C:/Windows/Fonts/Inkfree.ttf", 26)
    
    # -----------------------------------------------------------------
    # SECTION 1: TOP GREETING (결혼하는 이유 & 함께해달라는 말)
    # -----------------------------------------------------------------
    start_y = 150
    line_spacing = 42
    
    if greeting_type == "couple":
        greeting_lines_1 = [
            "처음 한눈에 반했던 순간부터",
            "그동안 쌓아왔던 기억과 추억들",
            "그리고 앞으로 그려나갈 미래까지",
            "평생을 친구이자 부부, 그리고 가족으로",
            "함께 걸어가고자 합니다."
        ]
        greeting_lines_2 = [
            "사랑하는 사람과 평생을 약속하는 시작의 날,",
            "귀한 걸음으로 함께해 주시어 축복해 주세요."
        ]
    else:
        greeting_lines_1 = [
            "선명하지 않은 먼 길도",
            "함께라면 두렵지 않은 사람을 만났습니다.",
            "친구로 함께 자라 어른이 되었고",
            "연인이 되어 다섯 번의 가을을 맞았으며",
            "이제 가족이라는 이름으로 같은 내일을 꿈꾸려 합니다."
        ]
        greeting_lines_2 = [
            "소중한 약속의 순간에 함께해 주세요."
        ]
        
    cur_y = start_y
    for line in greeting_lines_1:
        draw_centered_text(draw, cur_y, line, f_greeting, INK_DARK)
        cur_y += line_spacing
        
    cur_y += 24
    for line in greeting_lines_2:
        draw_centered_text(draw, cur_y, line, f_greeting_bold, INK_DARK)
        cur_y += line_spacing
        
    # -----------------------------------------------------------------
    # SECTION 2: PARENTS & BRIDE / GROOM (부모님 - 신랑 신부)
    # -----------------------------------------------------------------
    cur_y += 50
    parents_p1 = "박금용 · 손선미  의 아들   상현"
    parents_p2 = "이종봉 · 문태숙  의 딸     가경"
    
    draw_centered_text(draw, cur_y, parents_p1, f_parents_lbl, INK_DARK)
    cur_y += 40
    draw_centered_text(draw, cur_y, parents_p2, f_parents_lbl, INK_DARK)
    
    # -----------------------------------------------------------------
    # SECTION 3: CENTER HEART QR CODE (Surrounded with QR texture)
    # -----------------------------------------------------------------
    cur_y += 55
    qr_w = 340
    heart_qr = build_user_requested_heart_qr(target_width=qr_w, mode=qr_mode)
    
    # Soft cast shadow under heart
    shadow = Image.new("RGBA", (qr_w + 30, heart_qr.height + 30), (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(shadow)
    pts_s = []
    for deg in range(360):
        t = math.radians(deg)
        x = 16 * (math.sin(t) ** 3)
        y = -(13 * math.cos(t) - 5 * math.cos(2*t) - 2 * math.cos(3*t) - math.cos(4*t))
        pts_s.append(((qr_w+30)/2 + x * (qr_w+30)/33.0, (heart_qr.height+30)*0.45 + y * (qr_w+30)/33.0))
    sdraw.polygon(pts_s, fill=(35, 30, 25, 25))
    shadow = shadow.filter(ImageFilter.GaussianBlur(12))
    
    qr_x = (CARD_W - qr_w) // 2
    card.paste(shadow, (qr_x - 15, cur_y - 10), shadow)
    card.paste(heart_qr, (qr_x, cur_y), heart_qr)
    
    cur_y += heart_qr.height + 16
    draw_centered_text(draw, cur_y, "모바일 청첩장", f_qr_caption, INK_MED)
    
    # -----------------------------------------------------------------
    # SECTION 4: LOCATION, VENUE & TRANSPORTATION DETAILS
    # -----------------------------------------------------------------
    cur_y += 55
    
    # Date & Time
    draw_centered_text(draw, cur_y, "2027년 2월 13일 토요일 오후 12시 10분", f_venue_date, INK_DARK)
    cur_y += 44
    draw_centered_text(draw, cur_y, "원주 빌라드아모르 르블루씨엘홀", f_venue_hall, INK_DARK)
    cur_y += 36
    draw_centered_text(draw, cur_y, "강원특별자치도 원주시 북원로 2888 (우산동 14-2)", f_venue_addr, INK_MED)
    
    cur_y += 44
    div_w = 460
    div_x = (CARD_W - div_w) // 2
    draw.line((div_x, cur_y, div_x + div_w, cur_y), fill=BORDER_COL, width=1)
    
    cur_y += 36
    
    trans_items = [
        ("오시는 길", "영동고속도로 원주 IC에서 횡성 방향 30m 우측"),
        ("대중교통", "원주시외버스터미널 · 원주역에서 시내버스 이용 (장양초 하차)"),
        ("주차안내", "웨딩홀 전용 무료 주차장 (동시 2,000대 무료 주차)"),
        ("문의전화", "033-748-1000")
    ]
    
    block_w = 780
    start_tx = (CARD_W - block_w) // 2
    val_offset = start_tx + 120
    
    for label, val in trans_items:
        draw.text((start_tx, cur_y), label, font=f_trans_lbl, fill=INK_DARK)
        draw.text((start_tx + 95, cur_y), "|", font=f_trans_lbl, fill=BORDER_COL)
        draw.text((val_offset, cur_y), val, font=f_trans_val, fill=INK_MED)
        cur_y += 34
        
    # Footer
    draw_centered_text(draw, 1750, "Sanghyun & Gagyeong", f_footer_eng, (170, 165, 158))
    
    return card

def verify_full_card_qr(card_img):
    detector = cv2.QRCodeDetector()
    cv_img = cv2.cvtColor(np.array(card_img), cv2.COLOR_RGB2BGR)
    val, pts, _ = detector.detectAndDecode(cv_img)
    return val

if __name__ == "__main__":
    print("Generating Back Card with user requested heart QR...")
    card_diamond = build_new_back_card("gowun_batang", qr_mode="diamond", greeting_type="couple")
    v_diamond = verify_full_card_qr(card_diamond)
    print(f"Diamond Full Card QR Scan Result: '{v_diamond}'")
    card_diamond.save("output/paper_cards/뒷면.png")
    
    # Save heart standalone image to img/qr_heart.png so paper_card_editor.html can use it!
    h_qr = build_user_requested_heart_qr(target_width=340, mode="diamond")
    h_qr.save("img/qr_heart.png")
    print("Saved output/paper_cards/뒷면.png and img/qr_heart.png")
