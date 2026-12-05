"""
Build paper wedding cards (105mm x 155mm @ 300 DPI) with EXACT REFERENCE RHYTHM,
DEAD-CENTERED ALIGNMENT, and COMFORTABLE VERTICAL BALANCE:
- Overall composition shifted down by ~75px so top margin has breathing room:
    - Vertical photos: py = 315 (top margin ~160px, bottom margin ~324px)
    - Horizontal photo: py = 480 (top margin ~324px, bottom margin ~329px)
- Top text: '결혼합니다.' centered, 130px above photo
- Photo: 100% full uncropped framing with subtle 1px hairline border
- Below photo:
    1. Photo bottom to Names top: 55px (tight pairing)
    2. 박상현 그리고 이가경 (CENTERED)
    3. Names bottom to Date top: 140px (wide, generous breathing margin)
    4. 2027. 2. 13. (SAT) PM 12:10 (CENTERED)
    5. Date to Venue: 32px (tight pairing)
    6. 원주 빌라드아모르 4층 르블루씨엘홀 (CENTERED)

Applied to all candidate photos:
1. 야외 잔디밭 (img/gallery/20.jpg) - Color & B&W
2. 스튜디오 생화 (img/wide.jpg) - Color & B&W
3. 자판기 스트릿 (img/vending_machine.jpg) - Color & B&W
4. 이자카야 거리 (img/izakaya_street.jpg) - Color & B&W
"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import os
import shutil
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

def render_exact_card(photo_path, is_landscape=False, mode='color', date_str='2027. 2. 13. (SAT) PM 12:10'):
    card = get_paper()
    draw = ImageDraw.Draw(card)
    
    im = Image.open(photo_path).convert('RGB')
    if is_landscape:
        photo_w = 750
        photo_h = int(photo_w * im.height / im.width) # ~500px
        px = (CARD_W - photo_w) // 2
        py = 515  # Shifted down (+35px) for harmonious vertical center
    else:
        photo_w = 580
        photo_h = int(photo_w * im.height / im.width) # ~870px, 100% full uncropped
        px = (CARD_W - photo_w) // 2
        py = 355  # Shifted down (+40px) for optimal vertical balance (top 209px, bottom 272px)
        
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
    
    # ---------------------------------------------------------
    # 1. Top text: '결혼합니다.' DEAD CENTERED, 130px above photo
    # ---------------------------------------------------------
    f_top = ImageFont.truetype('tools/fonts/GowunDodum-Regular.ttf', 26)
    top_text = '결혼합니다.'
    bb_top = draw.textbbox((0, 0), top_text, font=f_top)
    tw_top = bb_top[2] - bb_top[0]
    th_top = bb_top[3] - bb_top[1]
    y_top = py - 130 - th_top
    draw.text(((CARD_W - tw_top) // 2, y_top), top_text, font=f_top, fill=INK_DARK)
    
    # ---------------------------------------------------------
    # 2. Bottom text: EXACT REFERENCE RHYTHM
    # ---------------------------------------------------------
    f_hw = ImageFont.truetype('tools/fonts/pinterest/KyoboHand2022.ttf', 46)
    f_and = ImageFont.truetype('tools/fonts/GowunDodum-Regular.ttf', 22)
    f_date = ImageFont.truetype('C:/Windows/Fonts/georgia.ttf', 26)
    f_venue = ImageFont.truetype('tools/fonts/GowunDodum-Regular.ttf', 24)
    
    # Step 1: Photo bottom to Names top = 55px (tight pairing)
    ty_names = py + photo_h + 55
    
    # Line 1: Names DEAD CENTERED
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
    
    # Names ink bottom:
    names_ink_bottom = ty_names + bb_n1[3]
    
    # Step 2: Names bottom to Date top = 140px (wide generous breathing gap)
    ty_date = names_ink_bottom + 140
    
    # Line 2: Date DEAD CENTERED
    bb_d = draw.textbbox((0, 0), date_str, font=f_date)
    w_d = bb_d[2] - bb_d[0]
    date_x = (CARD_W - w_d) // 2
    draw.text((date_x, ty_date), date_str, font=f_date, fill=INK_DATE)
    
    # Date ink bottom:
    date_ink_bottom = ty_date + bb_d[3]
    
    # Step 3: Date bottom to Venue top = 30px (tight grouping)
    ty_venue = date_ink_bottom + 30
    
    # Line 3: Venue DEAD CENTERED
    venue_str = '원주 빌라드아모르 4층 르블루씨엘홀'
    bb_v = draw.textbbox((0, 0), venue_str, font=f_venue)
    w_v = bb_v[2] - bb_v[0]
    venue_x = (CARD_W - w_v) // 2
    draw.text((venue_x, ty_venue), venue_str, font=f_venue, fill=INK_DARK)
    
    return card

def make_mockup(card_img, out_path):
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

if __name__ == '__main__':
    out_dir = 'output/paper_cards'
    art_dir = r'C:\Users\pshyu\.gemini\antigravity\brain\90308072-c840-4aae-9a8e-acf47a12716f'
    os.makedirs(out_dir, exist_ok=True)
    
    # 1. 야외 잔디밭 (Outdoor)
    print("Building Shifted Grass Field...")
    c_g_c = render_exact_card('img/gallery/20.jpg', is_landscape=False, mode='color')
    c_g_c.save(f'{out_dir}/야외_컬러.png')
    make_mockup(c_g_c, f'{out_dir}/mockup_야외_컬러.jpg')
    
    c_g_bw = render_exact_card('img/gallery/20.jpg', is_landscape=False, mode='bw')
    c_g_bw.save(f'{out_dir}/야외_흑백.png')
    make_mockup(c_g_bw, f'{out_dir}/mockup_야외_흑백.jpg')
    
    # 2. 자판기 스트릿 (Vending)
    print("Building Shifted Vending Machine...")
    c_v_c = render_exact_card('img/vending_machine.jpg', is_landscape=False, mode='color')
    c_v_c.save(f'{out_dir}/자판기_컬러.png')
    make_mockup(c_v_c, f'{out_dir}/mockup_자판기_컬러.jpg')
    
    c_v_bw = render_exact_card('img/vending_machine.jpg', is_landscape=False, mode='bw')
    c_v_bw.save(f'{out_dir}/자판기_흑백.png')
    make_mockup(c_v_bw, f'{out_dir}/mockup_자판기_흑백.jpg')
    
    # 3. 이자카야 거리 (Izakaya)
    print("Building Shifted Izakaya Street...")
    c_iz_c = render_exact_card('img/izakaya_street.jpg', is_landscape=False, mode='color')
    c_iz_c.save(f'{out_dir}/이자카야_컬러.png')
    make_mockup(c_iz_c, f'{out_dir}/mockup_이자카야_컬러.jpg')
    
    c_iz_bw = render_exact_card('img/izakaya_street.jpg', is_landscape=False, mode='bw')
    c_iz_bw.save(f'{out_dir}/이자카야_흑백.png')
    make_mockup(c_iz_bw, f'{out_dir}/mockup_이자카야_흑백.jpg')
    
    # 4. 스튜디오 생화 (Studio)
    print("Building Shifted Studio Table...")
    c_s_c = render_exact_card('img/wide.jpg', is_landscape=True, mode='color')
    c_s_c.save(f'{out_dir}/스튜디오_컬러.png')
    make_mockup(c_s_c, f'{out_dir}/mockup_스튜디오_컬러.jpg')
    
    c_s_bw = render_exact_card('img/wide.jpg', is_landscape=True, mode='bw')
    c_s_bw.save(f'{out_dir}/스튜디오_흑백.png')
    make_mockup(c_s_bw, f'{out_dir}/mockup_스튜디오_흑백.jpg')
    
    # Copy all to brain artifact directory
    artifacts = [
        '야외_컬러.png', '야외_흑백.png',
        '자판기_컬러.png', '자판기_흑백.png',
        '이자카야_컬러.png', '이자카야_흑백.png',
        '스튜디오_컬러.png', '스튜디오_흑백.png',
        'mockup_grass_field_color.jpg', 'mockup_grass_field_bw.jpg',
        'mockup_vending_color.jpg', 'mockup_vending_bw.jpg',
        'mockup_izakaya_color.jpg', 'mockup_izakaya_bw.jpg',
        'mockup_studio_table_color.jpg', 'mockup_studio_table_bw.jpg',
        'front_grass_field_color_300dpi.png', 'front_grass_field_bw_300dpi.png',
        'front_vending_color_300dpi.png', 'front_vending_bw_300dpi.png',
        'front_izakaya_color_300dpi.png', 'front_izakaya_bw_300dpi.png',
        'front_studio_table_color_300dpi.png', 'front_studio_table_bw_300dpi.png',
        '뒷면.png'
    ]
    for a in artifacts:
        p = os.path.join(out_dir, a)
        if os.path.exists(p):
            shutil.copy2(p, os.path.join(art_dir, a))
        
    # Build Comparisons
    # A. 야외 잔디밭 컬러 vs 흑백 비교
    comp_w, comp_h = 1920, 1200
    comp = Image.new('RGB', (comp_w, comp_h), (28, 30, 32))
    h_s = 960
    w_s = int(CARD_W * h_s / CARD_H)
    im1 = c_g_c.resize((w_s, h_s), Image.Resampling.LANCZOS)
    im2 = c_g_bw.resize((w_s, h_s), Image.Resampling.LANCZOS)
    gap = 140
    total = w_s * 2 + gap
    sx = (comp_w - total) // 2
    sy = (comp_h - h_s) // 2 + 25
    comp.paste(im1, (sx, sy))
    comp.paste(im2, (sx + w_s + gap, sy))
    cdraw = ImageDraw.Draw(comp)
    f_lbl = ImageFont.truetype('tools/fonts/GowunDodum-Regular.ttf', 26)
    cdraw.text((sx + 60, sy - 55), '야외 잔디밭 컷 (하향 조정 컬러)', font=f_lbl, fill=(240, 236, 230))
    cdraw.text((sx + w_s + gap + 60, sy - 55), '야외 잔디밭 컷 (하향 조정 흑백)', font=f_lbl, fill=(240, 236, 230))
    comp.save(f'{out_dir}/comparison_grass_field.jpg', quality=95)
    shutil.copy2(f'{out_dir}/comparison_grass_field.jpg', os.path.join(art_dir, 'comparison_grass_field.jpg'))
    
    # B. 자판기 컬러 vs 흑백 비교
    comp_v = Image.new('RGB', (comp_w, comp_h), (28, 30, 32))
    im_v1 = c_v_c.resize((w_s, h_s), Image.Resampling.LANCZOS)
    im_v2 = c_v_bw.resize((w_s, h_s), Image.Resampling.LANCZOS)
    comp_v.paste(im_v1, (sx, sy))
    comp_v.paste(im_v2, (sx + w_s + gap, sy))
    cdraw_v = ImageDraw.Draw(comp_v)
    cdraw_v.text((sx + 60, sy - 55), '자판기 스트릿 컷 (하향 조정 컬러)', font=f_lbl, fill=(240, 236, 230))
    cdraw_v.text((sx + w_s + gap + 60, sy - 55), '자판기 스트릿 컷 (하향 조정 흑백)', font=f_lbl, fill=(240, 236, 230))
    comp_v.save(f'{out_dir}/comparison_vending_machine.jpg', quality=95)
    shutil.copy2(f'{out_dir}/comparison_vending_machine.jpg', os.path.join(art_dir, 'comparison_vending_machine.jpg'))

    # C. 4-Photo Master Board
    comp4_w, comp4_h = 2500, 1200
    comp4 = Image.new('RGB', (comp4_w, comp4_h), (24, 26, 28))
    h4 = 820
    w4 = int(CARD_W * h4 / CARD_H)
    s_g = c_g_c.resize((w4, h4), Image.Resampling.LANCZOS)
    s_s = c_s_c.resize((w4, h4), Image.Resampling.LANCZOS)
    s_v = c_v_c.resize((w4, h4), Image.Resampling.LANCZOS)
    s_iz = c_iz_c.resize((w4, h4), Image.Resampling.LANCZOS)
    gap4 = 45
    total4 = w4 * 4 + gap4 * 3
    sx4 = (comp4_w - total4) // 2
    sy4 = (comp4_h - h4) // 2 + 35
    comp4.paste(s_g, (sx4, sy4))
    comp4.paste(s_s, (sx4 + w4 + gap4, sy4))
    comp4.paste(s_v, (sx4 + (w4 + gap4) * 2, sy4))
    comp4.paste(s_iz, (sx4 + (w4 + gap4) * 3, sy4))
    c4draw = ImageDraw.Draw(comp4)
    f_t = ImageFont.truetype('tools/fonts/GowunDodum-Regular.ttf', 30)
    f_lbl4 = ImageFont.truetype('tools/fonts/GowunDodum-Regular.ttf', 22)
    c4draw.text(((comp4_w - 600) // 2, 45), '전체 하향 밸런스 조정 4종 최종 비교 (컬러)', font=f_t, fill=(245, 240, 235))
    labels4 = ['1. 야외 잔디밭 컷', '2. 스튜디오 생화 컷', '3. 자판기 스트릿 컷', '4. 이자카야 거리 컷']
    for idx, lbl in enumerate(labels4):
        cx = sx4 + idx * (w4 + gap4)
        bb = c4draw.textbbox((0, 0), lbl, font=f_lbl4)
        lw = bb[2] - bb[0]
        c4draw.text((cx + (w4 - lw) // 2, sy4 - 40), lbl, font=f_lbl4, fill=(225, 220, 212))
    comp4.save(f'{out_dir}/comparison_4_photos_all.jpg', quality=95)
    shutil.copy2(f'{out_dir}/comparison_4_photos_all.jpg', os.path.join(art_dir, 'comparison_4_photos_all.jpg'))

    print("All shifted cards generated successfully!")
