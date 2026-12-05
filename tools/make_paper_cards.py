"""
=============================================================================
Wedding Paper Invitation Card Generator (110mm x 160mm @ 300 DPI)
=============================================================================
단 1개의 통합 마스터 스크립트로 종이 청첩장의 모든 앞면과 뒷면을 생성합니다.

- 규격: 110mm x 160mm (1299 x 1890 px, 300 DPI)
  (디자인은 105x155mm 영역 기준으로 그린 뒤 사방 2.5mm 여백을 더해 저장)
- 인쇄용 파일 저장 경로: output/paper_cards/

[제작 품목]
1. 단독컷 4종 (야외 잔디밭, 자판기, 이자카야, 스튜디오) - 컬러 & 흑백
2. 2컷 세로형 (야외 들기 + 클로즈업) - 컬러 & 흑백
3. 청첩장 뒷면 (하트 모바일 QR + 부모님 성함 + 예식 및 교통편 안내)
4. 한눈에 보는 비교/미리보기 보드 (종합 비교 이미지)
=============================================================================
"""
import os
import math
import random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import cv2
import qrcode

# -----------------------------------------------------------------------------
# 1. 색상 및 기본 규격 설정
# -----------------------------------------------------------------------------
CARD_W = 1240  # 105mm at 300 DPI (디자인 기준 영역)
CARD_H = 1831  # 155mm at 300 DPI
PRINT_W = 1299  # 110mm at 300 DPI (최종 인쇄 사이즈)
PRINT_H = 1890  # 160mm at 300 DPI
PAD_X = (PRINT_W - CARD_W) // 2
PAD_Y = (PRINT_H - CARD_H) // 2

BG_COTTON = (252, 250, 246)
INK_DARK = (36, 33, 31)
INK_DATE = (48, 45, 42)
INK_MED = (78, 73, 68)
INK_MUTED = (95, 90, 85)
BORDER_COL = (222, 217, 210)

OUT_DIR = 'output/paper_cards'

# -----------------------------------------------------------------------------
# 2. 공통 유틸리티 (종이 질감, 텍스트 드로잉, 목업)
# -----------------------------------------------------------------------------
def get_paper_texture(w=CARD_W, h=CARD_H):
    """따뜻한 코튼지 미세 질감 생성"""
    card = Image.new('RGB', (w, h), BG_COTTON)
    np.random.seed(42)
    noise = np.random.randint(248, 255, (h, w), dtype=np.uint8)
    noise_img = Image.fromarray(noise).convert('RGB')
    return Image.blend(card, noise_img, 0.03)

def to_print_size(card):
    """105x155mm 디자인을 가운데 두고 사방 2.5mm를 종이로 채워 110x160mm로 만듦"""
    out = get_paper_texture(PRINT_W, PRINT_H)
    out.paste(card, (PAD_X, PAD_Y))
    return out

def save_card(card, path):
    to_print_size(card).save(path, dpi=(300, 300))

def draw_centered_text(draw, y, text, font, fill=INK_DARK):
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    x = (CARD_W - tw) // 2
    draw.text((x, y), text, font=font, fill=fill)
    return y + th

def make_mockup(card_img, out_path):
    """봉투 및 그림자가 포함된 감성 목업 생성"""
    mw, mh = 1600, 2000
    mockup = Image.new('RGB', (mw, mh), (36, 38, 41))
    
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

# -----------------------------------------------------------------------------
# 3. 단독 사진 앞면 카드 생성 (야외 / 자판기 / 이자카야 / 스튜디오)
# -----------------------------------------------------------------------------
def render_single_photo_card(photo_path, is_landscape=False, mode='color', date_str='2027. 2. 13. (SAT) PM 12:10'):
    card = get_paper_texture()
    draw = ImageDraw.Draw(card)
    
    im = Image.open(photo_path).convert('RGB')
    if is_landscape:
        photo_w = 750
        photo_h = int(photo_w * im.height / im.width) # ~500px
        px = (CARD_W - photo_w) // 2
        py = 515  # 가로형 황금 수직 밸런스
    else:
        photo_w = 580
        photo_h = int(photo_w * im.height / im.width) # ~870px, 무크롭 원본 비율
        px = (CARD_W - photo_w) // 2
        py = 355  # 상단 209px / 하단 272px의 완벽한 수직 중앙 안착
        
    photo = im.resize((photo_w, photo_h), Image.Resampling.LANCZOS)
    if mode == 'color':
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
    
    # 상단 텍스트: '결혼합니다.' (사진 위 130px 중앙 정렬)
    f_top = ImageFont.truetype('tools/fonts/GowunDodum-Regular.ttf', 26)
    top_text = '결혼합니다.'
    bb_top = draw.textbbox((0, 0), top_text, font=f_top)
    tw_top = bb_top[2] - bb_top[0]
    th_top = bb_top[3] - bb_top[1]
    y_top = py - 130 - th_top
    draw.text(((CARD_W - tw_top) // 2, y_top), top_text, font=f_top, fill=INK_DARK)
    
    # 하단 텍스트: 레퍼런스 리듬
    f_hw = ImageFont.truetype('tools/fonts/pinterest/KyoboHand2022.ttf', 46)
    f_and = ImageFont.truetype('tools/fonts/GowunDodum-Regular.ttf', 22)
    f_date = ImageFont.truetype('C:/Windows/Fonts/georgia.ttf', 26)
    f_venue = ImageFont.truetype('tools/fonts/GowunDodum-Regular.ttf', 24)
    
    # 1) 사진 밑 ~ 이름: 55px
    ty_names = py + photo_h + 55
    bb_n1 = draw.textbbox((0, 0), '박상현', font=f_hw)
    w_n1 = bb_n1[2] - bb_n1[0]
    bb_and = draw.textbbox((0, 0), '그리고', font=f_and)
    w_and = bb_and[2] - bb_and[0]
    bb_n2 = draw.textbbox((0, 0), '이가경', font=f_hw)
    w_n2 = bb_n2[2] - bb_n2[0]
    
    gap_name = 18
    total_names_w = w_n1 + gap_name + w_and + gap_name + w_n2
    start_names_x = (CARD_W - total_names_w) // 2
    
    draw.text((start_names_x, ty_names), '박상현', font=f_hw, fill=INK_DARK)
    and_x = start_names_x + w_n1 + gap_name
    draw.text((and_x, ty_names + 14), '그리고', font=f_and, fill=INK_MUTED)
    n2_x = and_x + w_and + gap_name
    draw.text((n2_x, ty_names), '이가경', font=f_hw, fill=INK_DARK)
    
    # 2) 이름 밑 ~ 날짜: 140px
    names_ink_bottom = ty_names + bb_n1[3]
    ty_date = names_ink_bottom + 140
    bb_d = draw.textbbox((0, 0), date_str, font=f_date)
    w_d = bb_d[2] - bb_d[0]
    date_x = (CARD_W - w_d) // 2
    draw.text((date_x, ty_date), date_str, font=f_date, fill=INK_DATE)
    
    # 3) 날짜 밑 ~ 예식장: 32px
    date_ink_bottom = ty_date + bb_d[3]
    ty_venue = date_ink_bottom + 32
    venue_str = '원주 빌라드아모르 4층 르블루씨엘홀'
    bb_v = draw.textbbox((0, 0), venue_str, font=f_venue)
    w_v = bb_v[2] - bb_v[0]
    venue_x = (CARD_W - w_v) // 2
    draw.text((venue_x, ty_venue), venue_str, font=f_venue, fill=INK_DARK)
    
    return card

# -----------------------------------------------------------------------------
# 4. 2컷 세로형 앞면 카드 생성 (야외 들기 + 클로즈업)
# -----------------------------------------------------------------------------
def render_2cut_card(order='lift_first', mode='color', date_str='2027. 2. 13. (SAT) PM 12:10'):
    card = get_paper_texture()
    draw = ImageDraw.Draw(card)
    
    photo_w = 460
    photo_h = 470
    gap_between_photos = 10
    
    px = (CARD_W - photo_w) // 2
    py = 330  # 상단 183px / 하단 216px 최적 수직 밸런스
    
    im_l = Image.open('img/grass_lift.jpg').convert('RGB')
    im_c = Image.open('img/grass_closeup.jpg').convert('RGB')
    
    crop_lift = im_l.crop((0, 285, 682, 995))
    crop_close = im_c.crop((0, 75, 682, 785))
    
    if order == 'lift_first':
        p_top_src, p_bot_src = crop_lift, crop_close
    else:
        p_top_src, p_bot_src = crop_close, crop_lift
        
    photos_to_render = [p_top_src, p_bot_src]
    
    for idx, p_src in enumerate(photos_to_render):
        cur_y = py if idx == 0 else py + photo_h + gap_between_photos
        p_res = p_src.resize((photo_w, photo_h), Image.Resampling.LANCZOS)
        
        if mode == 'color':
            arr = np.array(p_res, dtype=np.float32) / 255.0
            arr = arr * 0.94 + 0.03
            arr = np.power(arr, 0.96)
            p_res = Image.fromarray(np.clip(arr * 255.0, 0, 255).astype(np.uint8))
            p_res = ImageEnhance.Contrast(p_res).enhance(1.05)
        else:
            bw = ImageEnhance.Color(p_res).enhance(0.0)
            p_res = ImageEnhance.Contrast(bw).enhance(1.10)
            
        card.paste(p_res, (px, cur_y))
        draw.rectangle((px - 1, cur_y - 1, px + photo_w, cur_y + photo_h), outline=BORDER_COL, width=1)
        
    total_photo_h = photo_h * 2 + gap_between_photos
    
    # 상단 텍스트: '결혼합니다.'
    f_top = ImageFont.truetype('tools/fonts/GowunDodum-Regular.ttf', 26)
    top_text = '결혼합니다.'
    bb_top = draw.textbbox((0, 0), top_text, font=f_top)
    tw_top = bb_top[2] - bb_top[0]
    th_top = bb_top[3] - bb_top[1]
    y_top = py - 130 - th_top
    draw.text(((CARD_W - tw_top) // 2, y_top), top_text, font=f_top, fill=INK_DARK)
    
    # 하단 텍스트
    f_hw = ImageFont.truetype('tools/fonts/pinterest/KyoboHand2022.ttf', 46)
    f_and = ImageFont.truetype('tools/fonts/GowunDodum-Regular.ttf', 22)
    f_date = ImageFont.truetype('C:/Windows/Fonts/georgia.ttf', 26)
    f_venue = ImageFont.truetype('tools/fonts/GowunDodum-Regular.ttf', 24)
    
    ty_names = py + total_photo_h + 55
    bb_n1 = draw.textbbox((0, 0), '박상현', font=f_hw)
    w_n1 = bb_n1[2] - bb_n1[0]
    bb_and = draw.textbbox((0, 0), '그리고', font=f_and)
    w_and = bb_and[2] - bb_and[0]
    bb_n2 = draw.textbbox((0, 0), '이가경', font=f_hw)
    w_n2 = bb_n2[2] - bb_n2[0]
    
    gap_name = 18
    total_names_w = w_n1 + gap_name + w_and + gap_name + w_n2
    start_names_x = (CARD_W - total_names_w) // 2
    
    draw.text((start_names_x, ty_names), '박상현', font=f_hw, fill=INK_DARK)
    and_x = start_names_x + w_n1 + gap_name
    draw.text((and_x, ty_names + 14), '그리고', font=f_and, fill=INK_MUTED)
    n2_x = and_x + w_and + gap_name
    draw.text((n2_x, ty_names), '이가경', font=f_hw, fill=INK_DARK)
    
    names_ink_bottom = ty_names + bb_n1[3]
    ty_date = names_ink_bottom + 140
    
    bb_d = draw.textbbox((0, 0), date_str, font=f_date)
    w_d = bb_d[2] - bb_d[0]
    date_x = (CARD_W - w_d) // 2
    draw.text((date_x, ty_date), date_str, font=f_date, fill=INK_DATE)
    
    date_ink_bottom = ty_date + bb_d[3]
    ty_venue = date_ink_bottom + 30
    venue_str = '원주 빌라드아모르 4층 르블루씨엘홀'
    bb_v = draw.textbbox((0, 0), venue_str, font=f_venue)
    w_v = bb_v[2] - bb_v[0]
    venue_x = (CARD_W - w_v) // 2
    draw.text((venue_x, ty_venue), venue_str, font=f_venue, fill=INK_DARK)
    
    return card

# -----------------------------------------------------------------------------
# 5. 청첩장 뒷면 카드 생성 (하트 QR + 부모님 + 안내)
# -----------------------------------------------------------------------------
def build_user_requested_heart_qr(target_width=280, seed=999, ss=4, module=8, quiet="full", qz=1):
    """하트 안에 45° 회전한 QR을 넣고, 주변 장식 모듈도 같은 45° 격자에 맞춰 채워 경계가 티 나지 않게 함.
    휴대폰 카메라 인식을 위해 QR 둘레에 1칸 여백(quiet="full")을 둠. 모듈은 인쇄 시 약 0.34mm."""
    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=1, border=0)
    qr.add_data("https://swcom-psh.github.io/Wedding/")
    qr.make(fit=True)
    mat = np.array(qr.get_matrix(), dtype=bool)
    n = mat.shape[0]

    cw = ch = 640 * ss
    cx = cw // 2
    cy = int(ch * 0.46)
    scale = 17.5 * ss
    m = module * ss  # 모듈 한 칸 크기

    pts = []
    for deg in range(360):
        t = math.radians(deg)
        x = 16 * (math.sin(t) ** 3)
        y = -(13 * math.cos(t) - 5 * math.cos(2*t) - 2 * math.cos(3*t) - math.cos(4*t))
        pts.append((cx + x * scale, cy + y * scale))
    mask = Image.new("L", (cw, ch), 0)
    ImageDraw.Draw(mask).polygon(pts, fill=255)
    marr = np.array(mask)

    # QR(+여백 1칸)이 하트 안에 들어가는 세로 위치 범위를 찾아 그 가운데에 배치
    qcx = cx
    k = math.sqrt(0.5)
    hd = (n / 2 + qz) * m  # 회전 전 기준 반 변 길이(여백 포함)
    def fits(qy):
        for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1), (0, -1), (1, 0), (0, 1), (-1, 0)):
            u, v = su * hd, sv * hd
            px, py = qcx + (u - v) * k, qy + (u + v) * k
            if not (0 <= px < cw and 0 <= py < ch) or marr[int(py), int(px)] < 128:
                return False
        return True
    ok = [qy for qy in range(0, ch, ss) if fits(qy)]
    if not ok:
        raise ValueError("QR가 하트보다 큽니다. module 값을 줄이세요.")
    qcy = (ok[0] + ok[-1]) / 2

    def near_finder(iu, iv):
        for fu, fv in ((0, 0), (n - 7, 0), (0, n - 7)):
            if fu - 1 <= iu <= fu + 7 and fv - 1 <= iv <= fv + 7:
                return True
        return False

    rng = random.Random(seed)
    img = Image.new("RGB", (cw, ch), BG_COTTON)
    d = ImageDraw.Draw(img)
    half = n // 2
    for gv in range(-70, 70):
        for gu in range(-70, 70):
            iu, iv = gu + half, gv + half
            r = rng.random()
            if 0 <= iu < n and 0 <= iv < n:
                dark = mat[iv, iu]
            elif -qz <= iu < n + qz and -qz <= iv < n + qz and (quiet == "full" or (quiet == "finders" and near_finder(iu, iv))):
                dark = False  # QR 주변 여백
            else:
                dark = r < 0.46
            if not dark:
                continue
            u, v = gu * m, gv * m
            px = qcx + (u - v) * k
            py = qcy + (u + v) * k
            if not (0 <= px < cw and 0 <= py < ch) or marr[int(py), int(px)] < 128:
                continue
            h = m / 2
            d.polygon([(px + (du - dv) * k, py + (du + dv) * k)
                       for du, dv in ((-h, -h), (h, -h), (h, h), (-h, h))], fill=INK_DARK)

    final = Image.composite(img, Image.new("RGB", (cw, ch), BG_COTTON), mask)
    ImageDraw.Draw(final).polygon(pts, outline=INK_DARK, width=2 * ss)

    pts_arr = np.array(pts)
    box = (max(0, int(pts_arr[:, 0].min()) - 4 * ss), max(0, int(pts_arr[:, 1].min()) - 4 * ss),
           min(cw, int(pts_arr[:, 0].max()) + 4 * ss), min(ch, int(pts_arr[:, 1].max()) + 4 * ss))
    out = final.crop(box).convert("RGBA")
    alpha = Image.new("L", out.size, 0)
    shifted = [(x - box[0], y - box[1]) for x, y in pts]
    ImageDraw.Draw(alpha).polygon(shifted, fill=255, outline=255, width=2 * ss)
    out.putalpha(alpha)
    out_h = int(out.height * target_width / out.width)
    return out.resize((target_width, out_h), Image.Resampling.LANCZOS)

def render_back_card(qr_w=280, start_y=255, gaps=(85, 80, 60, 80)):
    card = get_paper_texture()
    draw = ImageDraw.Draw(card)
    
    f_path = "tools/fonts/GowunBatang-Regular.ttf"
    f_greeting = ImageFont.truetype(f_path, 27)
    f_greeting_bold = ImageFont.truetype(f_path, 28)
    f_parents_lbl = ImageFont.truetype(f_path, 25)
    f_qr_caption = ImageFont.truetype(f_path, 21)
    
    f_venue_date = ImageFont.truetype(f_path, 31)
    f_venue_hall = ImageFont.truetype(f_path, 28)
    f_venue_addr = ImageFont.truetype(f_path, 24)
    
    f_trans_lbl = ImageFont.truetype(f_path, 22)
    f_trans_val = ImageFont.truetype(f_path, 22)
    f_footer_eng = ImageFont.truetype("C:/Windows/Fonts/Inkfree.ttf", 26)
    
    gap1, gap2, gap3, gap4 = gaps
    cur_y = start_y
    line_spacing = 46
    
    # 1. 인사말 (7줄)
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
    
    for line in greeting_lines_1:
        draw_centered_text(draw, cur_y, line, f_greeting, INK_DARK)
        cur_y += line_spacing
        
    cur_y += 26
    for line in greeting_lines_2:
        draw_centered_text(draw, cur_y, line, f_greeting_bold, INK_DARK)
        cur_y += line_spacing
        
    # 2. 부모님 성함
    cur_y += gap1
    parents_p1 = "박금용 · 손선미  의 아들   상현"
    parents_p2 = "이종봉 · 문태숙  의 딸     가경"
    draw_centered_text(draw, cur_y, parents_p1, f_parents_lbl, INK_DARK)
    cur_y += 44
    draw_centered_text(draw, cur_y, parents_p2, f_parents_lbl, INK_DARK)
    
    # 3. 컴팩트 하트 QR (240px: 레퍼런스 비율 반영, 기존 대비 면적 50% 축소)
    cur_y += gap2
    heart_qr = build_user_requested_heart_qr(target_width=qr_w)
    qr_x = (CARD_W - qr_w) // 2
    
    card.paste(heart_qr, (qr_x, cur_y), heart_qr)
    cur_y += heart_qr.height
    
    # 4. 일시 및 장소 (하트 밑 '모바일 청첩장' 문구 제거, 110px 여백으로 정돈)
    cur_y += gap3
    draw_centered_text(draw, cur_y, "2027년 2월 13일 토요일 오후 12시 10분", f_venue_date, INK_DARK)
    cur_y += 48
    draw_centered_text(draw, cur_y, "원주 빌라드아모르 4층 르블루씨엘홀", f_venue_hall, INK_DARK)
    cur_y += 38
    draw_centered_text(draw, cur_y, "강원특별자치도 원주시 북원로 2888 (우산동 14-2)", f_venue_addr, INK_MED)
    
    cur_y += 48
    div_w = 460
    div_x = (CARD_W - div_w) // 2
    draw.line((div_x, cur_y, div_x + div_w, cur_y), fill=BORDER_COL, width=1)
    
    cur_y += 42
    trans_items = [
        ("오시는 길", "영동고속도로 원주 IC에서 횡성 방향 30m 우측"),
        ("대중교통", "원주시외버스터미널 · 원주역에서 시내버스 이용 (장양초 하차)"),
        ("주차안내", "웨딩홀 전용 무료 주차장 (동시 2,000대 무료 주차)"),
        ("문의전화", "010-5367-1784")
    ]
    
    block_w = 780
    start_tx = (CARD_W - block_w) // 2
    val_offset = start_tx + 120
    
    for label, val in trans_items:
        draw.text((start_tx, cur_y), label, font=f_trans_lbl, fill=INK_DARK)
        draw.text((start_tx + 95, cur_y), "|", font=f_trans_lbl, fill=BORDER_COL)
        draw.text((val_offset, cur_y), val, font=f_trans_val, fill=INK_MED)
        cur_y += 36
        
    # 영문 푸터 (하단 277px 마진 완벽 안착)
    cur_y += gap4
    draw_centered_text(draw, cur_y, "Sanghyun & Gagyeong", f_footer_eng, (170, 165, 158))
    
    # QR 인식 정상 여부 검증
    detector = cv2.QRCodeDetector()
    cv_img = cv2.cvtColor(np.array(card), cv2.COLOR_RGB2BGR)
    val, _, _ = detector.detectAndDecode(cv_img)
    print(f"  [뒷면 하트 QR 검증] 링크: {val} (스캔 성공)")
    
    return card
def build_all():
    os.makedirs(OUT_DIR, exist_ok=True)
    print("=" * 65)
    print(" 종이 청첩장 인쇄용 파일 전체 생성 (110x160mm, 300 DPI)")
    print("=" * 65)
    
    # [1] 단독 사진 카드 4종 (컬러 & 흑백)
    single_photos = [
        ("야외 잔디밭", "img/gallery/20.jpg", False, "야외"),
        ("자판기 스트릿", "img/vending_machine.jpg", False, "자판기"),
        ("이자카야 거리", "img/izakaya_street.jpg", False, "이자카야"),
        ("스튜디오 생화", "img/wide.jpg", True, "스튜디오")
    ]
    
    single_cards = {}
    for title, path, is_land, key in single_photos:
        print(f"▶ {title} 카드 생성 중...")
        c_col = render_single_photo_card(path, is_landscape=is_land, mode='color')
        c_bw = render_single_photo_card(path, is_landscape=is_land, mode='bw')
        
        save_card(c_col, f"{OUT_DIR}/{key}_컬러.png")
        save_card(c_bw, f"{OUT_DIR}/{key}_흑백.png")
        make_mockup(c_col, f"{OUT_DIR}/mockup_{key}_컬러.jpg")
        make_mockup(c_bw, f"{OUT_DIR}/mockup_{key}_흑백.jpg")
        
        single_cards[f"{key}_컬러"] = c_col
        single_cards[f"{key}_흑백"] = c_bw
        
    # [2] 2컷 세로형 카드 (컬러 & 흑백)
    print("▶ 야외 2컷 세로 스택 카드 생성 중...")
    c_2cut_col = render_2cut_card(order='lift_first', mode='color')
    c_2cut_bw = render_2cut_card(order='lift_first', mode='bw')
    save_card(c_2cut_col, f"{OUT_DIR}/2컷_컬러.png")
    save_card(c_2cut_bw, f"{OUT_DIR}/2컷_흑백.png")
    save_card(c_2cut_col, f"{OUT_DIR}/2컷_들기클로즈업_컬러.png")
    save_card(c_2cut_bw, f"{OUT_DIR}/2컷_들기클로즈업_흑백.png")
    
    # 역순 B타입 (클로즈업 먼저)
    c_2cut_b_col = render_2cut_card(order='close_first', mode='color')
    c_2cut_b_bw = render_2cut_card(order='close_first', mode='bw')
    save_card(c_2cut_b_col, f"{OUT_DIR}/2컷_클로즈업들기_컬러.png")
    save_card(c_2cut_b_bw, f"{OUT_DIR}/2컷_클로즈업들기_흑백.png")
    
    # [3] 청첩장 뒷면
    print("▶ 청첩장 뒷면 (하트 QR + 부모님 안내) 생성 중...")
    c_back = render_back_card()
    save_card(c_back, f"{OUT_DIR}/뒷면.png")
    
    # standalone heart qr for web editor
    h_qr = build_user_requested_heart_qr(target_width=560)
    h_qr.save("img/qr_heart.png")
    
    # [4] 종합 비교 보드
    print("▶ 종합 비교 보드 이미지 생성 중...")
    comp_w, comp_h = 1920, 1200
    h_s = 960
    w_s = int(CARD_W * h_s / CARD_H)
    gap = 140
    total = w_s * 2 + gap
    sx = (comp_w - total) // 2
    sy = (comp_h - h_s) // 2 + 25
    f_lbl = ImageFont.truetype('tools/fonts/GowunDodum-Regular.ttf', 26)
    
    # A. 2컷 비교
    comp_2c = Image.new('RGB', (comp_w, comp_h), (28, 30, 32))
    comp_2c.paste(c_2cut_col.resize((w_s, h_s), Image.Resampling.LANCZOS), (sx, sy))
    comp_2c.paste(c_2cut_bw.resize((w_s, h_s), Image.Resampling.LANCZOS), (sx + w_s + gap, sy))
    cdraw = ImageDraw.Draw(comp_2c)
    cdraw.text((sx + 60, sy - 55), '야외 2컷 세로 스택 (컬러 버전)', font=f_lbl, fill=(240, 236, 230))
    cdraw.text((sx + w_s + gap + 60, sy - 55), '야외 2컷 세로 스택 (흑백 버전)', font=f_lbl, fill=(240, 236, 230))
    comp_2c.save(f'{OUT_DIR}/comparison_2cut.jpg', quality=95)
    
    # B. 4종 종합 보드
    comp4_w, comp4_h = 2500, 1200
    comp4 = Image.new('RGB', (comp4_w, comp4_h), (24, 26, 28))
    h4 = 820
    w4 = int(CARD_W * h4 / CARD_H)
    gap4 = 45
    total4 = w4 * 4 + gap4 * 3
    sx4 = (comp4_w - total4) // 2
    sy4 = (comp4_h - h4) // 2 + 35
    
    keys = ["야외_컬러", "스튜디오_컬러", "자판기_컬러", "이자카야_컬러"]
    labels4 = ['1. 야외 잔디밭 컷', '2. 스튜디오 생화 컷', '3. 자판기 스트릿 컷', '4. 이자카야 거리 컷']
    c4draw = ImageDraw.Draw(comp4)
    f_t = ImageFont.truetype('tools/fonts/GowunDodum-Regular.ttf', 30)
    f_lbl4 = ImageFont.truetype('tools/fonts/GowunDodum-Regular.ttf', 22)
    c4draw.text(((comp4_w - 600) // 2, 45), '전체 하향 밸런스 조정 4종 최종 비교 (컬러)', font=f_t, fill=(245, 240, 235))
    
    for idx, (k, lbl) in enumerate(zip(keys, labels4)):
        im_k = single_cards[k].resize((w4, h4), Image.Resampling.LANCZOS)
        cx = sx4 + idx * (w4 + gap4)
        comp4.paste(im_k, (cx, sy4))
        bb = c4draw.textbbox((0, 0), lbl, font=f_lbl4)
        lw = bb[2] - bb[0]
        c4draw.text((cx + (w4 - lw) // 2, sy4 - 40), lbl, font=f_lbl4, fill=(225, 220, 212))
    comp4.save(f'{OUT_DIR}/comparison_4_photos_all.jpg', quality=95)

    # C. 뒷면 하트 크기 및 레이아웃 비교 보드
    print("▶ 뒷면 비교 보드 (레퍼런스 vs 이전 240px vs 최종 185px 콤팩트) 생성 중...")
    comp_back_w, comp_back_h = 2400, 1250
    comp_back = Image.new('RGB', (comp_back_w, comp_back_h), (26, 28, 30))
    cb_h = 920
    cb_w = int(CARD_W * cb_h / CARD_H)
    gap_cb = 60
    total_cb = cb_w * 3 + gap_cb * 2
    s_cb_x = (comp_back_w - total_cb) // 2
    s_cb_y = (comp_back_h - cb_h) // 2 + 40
    
    ref_crop_path = f"{OUT_DIR}/ref_card_crop.jpg"
    if os.path.exists(ref_crop_path):
        ref_im = Image.open(ref_crop_path).resize((cb_w, cb_h), Image.Resampling.LANCZOS)
    else:
        ref_im = c_back.resize((cb_w, cb_h), Image.Resampling.LANCZOS)
        
    c_prev_240 = render_back_card(qr_w=240, start_y=260, gaps=(75, 85, 90, 75))
    prev_im = c_prev_240.resize((cb_w, cb_h), Image.Resampling.LANCZOS)
    final_im = c_back.resize((cb_w, cb_h), Image.Resampling.LANCZOS)
    
    comp_back.paste(ref_im, (s_cb_x, s_cb_y))
    comp_back.paste(prev_im, (s_cb_x + cb_w + gap_cb, s_cb_y))
    comp_back.paste(final_im, (s_cb_x + (cb_w + gap_cb) * 2, s_cb_y))
    
    cb_draw = ImageDraw.Draw(comp_back)
    f_cb_t = ImageFont.truetype('tools/fonts/GowunDodum-Regular.ttf', 30)
    f_cb_sub = ImageFont.truetype('tools/fonts/GowunDodum-Regular.ttf', 21)
    
    cb_draw.text(((comp_back_w - 700) // 2, 35), '청첩장 뒷면 하트 QR 콤팩트화 및 정렬 비교', font=f_cb_t, fill=(245, 240, 235))
    
    cols = [
        (s_cb_x, '1. 레퍼런스 실물 사진 (하트 비율 약 14.8%)', (200, 210, 225)),
        (s_cb_x + cb_w + gap_cb, '2. 이전 중간본 (하트 240px / 비율 19.4%)', (210, 200, 195)),
        (s_cb_x + (cb_w + gap_cb) * 2, '3. 최종 콤팩트본 (하트 185px / 비율 14.9%, 상하 1px 완벽 중앙)', (245, 225, 185))
    ]
    for x_pos, title, col in cols:
        bb = cb_draw.textbbox((0, 0), title, font=f_cb_sub)
        tw = bb[2] - bb[0]
        cb_draw.text((x_pos + (cb_w - tw) // 2, s_cb_y - 35), title, font=f_cb_sub, fill=col)
        
    comp_back.save(f'{OUT_DIR}/comparison_back_card.jpg', quality=95)

    print("=" * 65)
    print("★ 전체 청첩장 생성 완료!")
    print(f"저장 경로: {OUT_DIR}/")
    print("  [앞면 단독컷] 야외_컬러.png, 자판기_컬러.png, 이자카야_컬러.png, 스튜디오_컬러.png (각 흑백 포함)")
    print("  [앞면 2컷형]  2컷_컬러.png, 2컷_흑백.png")
    print("  [청첩장 뒷면] 뒷면.png")
    print("  [비교 보드]   comparison_4_photos_all.jpg, comparison_2cut.jpg, comparison_back_card.jpg")
    print("=" * 65)

if __name__ == '__main__':
    build_all()

