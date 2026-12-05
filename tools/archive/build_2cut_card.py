"""
Build the 2-Cut Stacked Wedding Invitation Cards (105mm x 155mm @ 300 DPI)
stacking the two uploaded outdoor grass photos vertically (위, 아래로 쌓아서):
- Photo A: Outdoor Grass Lift (Full body)
- Photo B: Outdoor Grass Sitting Closeup (Emotional closeup)

All text spacing, font styling, and dead-center alignment are strictly preserved:
- Top text: '결혼합니다.' centered, 130px above top photo
- 2 Photos: stacked vertically with clean 10px white gap and 1px hairline border
- Below bottom photo:
    - 55px gap to '박상현 그리고 이가경' (centered)
    - 140px generous breathing gap to '2027. 2. 13. (SAT) PM 12:10' (centered)
    - 30px gap to '원주 빌라드아모르 4층 르블루씨엘홀' (centered)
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

def render_2cut_card(order='lift_first', mode='color', date_str='2027. 2. 13. (SAT) PM 12:10'):
    card = get_paper()
    draw = ImageDraw.Draw(card)
    
    photo_w = 460
    photo_h = 470
    gap_between_photos = 10
    
    px = (CARD_W - photo_w) // 2
    py = 330 # Shifted down by +45px (was 285) for optimal vertical balance (top 183px, bottom 216px)
    
    im_l = Image.open('img/grass_lift.jpg').convert('RGB')
    im_c = Image.open('img/grass_closeup.jpg').convert('RGB')
    
    # Precise zero-crop framing for couple & bouquet
    crop_lift = im_l.crop((0, 285, 682, 995))     # bouquet at 300, shoes at 985
    crop_close = im_c.crop((0, 75, 682, 785))      # head at 130, bouquet at 700
    
    if order == 'lift_first':
        p_top_src, p_bot_src = crop_lift, crop_close
    else:
        p_top_src, p_bot_src = crop_close, crop_lift
        
    p1 = p_top_src.resize((photo_w, photo_h), Image.Resampling.LANCZOS)
    p2 = p_bot_src.resize((photo_w, photo_h), Image.Resampling.LANCZOS)
    
    for idx, p in enumerate([p1, p2]):
        if mode == 'color':
            arr = np.array(p, dtype=np.float32) / 255.0
            arr = arr * 0.94 + 0.03
            arr = np.power(arr, 0.96)
            p = Image.fromarray(np.clip(arr * 255.0, 0, 255).astype(np.uint8))
            p = ImageEnhance.Contrast(p).enhance(1.05)
        else:
            bw = ImageEnhance.Color(p).enhance(0.0)
            p = ImageEnhance.Contrast(bw).enhance(1.10)
            
        cur_y = py if idx == 0 else py + photo_h + gap_between_photos
        card.paste(p, (px, cur_y))
        draw.rectangle((px - 1, cur_y - 1, px + photo_w, cur_y + photo_h), outline=BORDER_COL, width=1)
        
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
    # 2. Bottom text: EXACT PRESERVED SPACING
    # ---------------------------------------------------------
    total_photo_h = photo_h * 2 + gap_between_photos
    ty_names = py + total_photo_h + 55
    
    f_hw = ImageFont.truetype('tools/fonts/pinterest/KyoboHand2022.ttf', 46)
    f_and = ImageFont.truetype('tools/fonts/GowunDodum-Regular.ttf', 22)
    f_date = ImageFont.truetype('C:/Windows/Fonts/georgia.ttf', 26)
    f_venue = ImageFont.truetype('tools/fonts/GowunDodum-Regular.ttf', 24)
    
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
    ty_date = names_ink_bottom + 140
    
    # Line 2: Date DEAD CENTERED
    bb_d = draw.textbbox((0, 0), date_str, font=f_date)
    w_d = bb_d[2] - bb_d[0]
    date_x = (CARD_W - w_d) // 2
    draw.text((date_x, ty_date), date_str, font=f_date, fill=INK_DATE)
    
    date_ink_bottom = ty_date + bb_d[3]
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
    
    # 1. Version A: Top = Lift (들기), Bottom = Closeup (클로즈업)
    print("Building 2-Cut Version A (Lift + Closeup)...")
    c_a_color = render_2cut_card(order='lift_first', mode='color')
    c_a_color.save(f'{out_dir}/2컷_들기클로즈업_컬러.png')
    c_a_color.save(f'{out_dir}/2컷_컬러.png')
    make_mockup(c_a_color, f'{out_dir}/mockup_2cut_color.jpg')
    
    c_a_bw = render_2cut_card(order='lift_first', mode='bw')
    c_a_bw.save(f'{out_dir}/2컷_들기클로즈업_흑백.png')
    c_a_bw.save(f'{out_dir}/2컷_흑백.png')
    make_mockup(c_a_bw, f'{out_dir}/mockup_2cut_bw.jpg')
    
    # 2. Version B: Top = Closeup (클로즈업), Bottom = Lift (들기)
    print("Building 2-Cut Version B (Closeup + Lift)...")
    c_b_color = render_2cut_card(order='close_first', mode='color')
    c_b_color.save(f'{out_dir}/2컷_클로즈업들기_컬러.png')
    make_mockup(c_b_color, f'{out_dir}/mockup_2cut_close_lift_color.jpg')
    
    c_b_bw = render_2cut_card(order='close_first', mode='bw')
    c_b_bw.save(f'{out_dir}/2컷_클로즈업들기_흑백.png')
    make_mockup(c_b_bw, f'{out_dir}/mockup_2cut_close_lift_bw.jpg')
    
    # Copy all to brain artifact directory
    artifacts = [
        '2컷_들기클로즈업_컬러.png', '2컷_들기클로즈업_흑백.png',
        '2컷_컬러.png', '2컷_흑백.png',
        '2컷_클로즈업들기_컬러.png', '2컷_클로즈업들기_흑백.png',
        'mockup_2cut_color.jpg', 'mockup_2cut_bw.jpg',
        'mockup_2cut_close_lift_color.jpg', 'mockup_2cut_close_lift_bw.jpg'
    ]
    for a in artifacts:
        p = os.path.join(out_dir, a)
        if os.path.exists(p):
            shutil.copy2(p, os.path.join(art_dir, a))
            
    # Build Comparisons
    # A. 2컷 대표작 (들기+클로즈업) 컬러 vs 흑백 비교
    comp_w, comp_h = 1920, 1200
    comp = Image.new('RGB', (comp_w, comp_h), (28, 30, 32))
    h_s = 960
    w_s = int(CARD_W * h_s / CARD_H)
    im1 = c_a_color.resize((w_s, h_s), Image.Resampling.LANCZOS)
    im2 = c_a_bw.resize((w_s, h_s), Image.Resampling.LANCZOS)
    gap = 140
    total = w_s * 2 + gap
    sx = (comp_w - total) // 2
    sy = (comp_h - h_s) // 2 + 25
    comp.paste(im1, (sx, sy))
    comp.paste(im2, (sx + w_s + gap, sy))
    cdraw = ImageDraw.Draw(comp)
    f_lbl = ImageFont.truetype('tools/fonts/GowunDodum-Regular.ttf', 26)
    cdraw.text((sx + 60, sy - 55), '야외 2컷 세로 스택 (컬러 버전)', font=f_lbl, fill=(240, 236, 230))
    cdraw.text((sx + w_s + gap + 60, sy - 55), '야외 2컷 세로 스택 (흑백 버전)', font=f_lbl, fill=(240, 236, 230))
    comp.save(f'{out_dir}/comparison_2cut.jpg', quality=95)
    shutil.copy2(f'{out_dir}/comparison_2cut.jpg', os.path.join(art_dir, 'comparison_2cut.jpg'))
    
    # B. 배열 순서 비교 (상단 들기 vs 상단 클로즈업)
    comp_order = Image.new('RGB', (comp_w, comp_h), (28, 30, 32))
    im_oa = c_a_color.resize((w_s, h_s), Image.Resampling.LANCZOS)
    im_ob = c_b_color.resize((w_s, h_s), Image.Resampling.LANCZOS)
    comp_order.paste(im_oa, (sx, sy))
    comp_order.paste(im_ob, (sx + w_s + gap, sy))
    cdraw_o = ImageDraw.Draw(comp_order)
    cdraw_o.text((sx + 30, sy - 55), 'A타입: [위] 들기 + [아래] 클로즈업', font=f_lbl, fill=(240, 236, 230))
    cdraw_o.text((sx + w_s + gap + 30, sy - 55), 'B타입: [위] 클로즈업 + [아래] 들기', font=f_lbl, fill=(240, 236, 230))
    comp_order.save(f'{out_dir}/comparison_2cut_orders.jpg', quality=95)
    shutil.copy2(f'{out_dir}/comparison_2cut_orders.jpg', os.path.join(art_dir, 'comparison_2cut_orders.jpg'))

    print("All 2-cut cards generated successfully!")

