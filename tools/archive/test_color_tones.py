"""
Analyze and recreate the reference aesthetic:
1. Soft Muted Film Tone (desaturate harsh colors, lift deep shadows, bright airy exposure)
2. Timeless Black & White (like classic Pinterest studio photography)
3. Warm Natural Editorial (softened contrast, romantic dusky rose)
Adjust photo scale to delicate 360px (matching the reference card's airy proportions).
"""
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
import cv2
import numpy as np
import os

CARD_W = 1240
CARD_H = 1831

p_couple = 'C:/Users/pshyu/.gemini/antigravity/brain/90308072-c840-4aae-9a8e-acf47a12716f/.user_uploaded/media_1794136564258_a1e331f1.jpg'
p_bouquet = 'C:/Users/pshyu/.gemini/antigravity/brain/90308072-c840-4aae-9a8e-acf47a12716f/.user_uploaded/media_1794136574815_89771ac9.jpg'

im_c_raw = Image.open(p_couple).convert('RGB')
im_b_raw = Image.open(p_bouquet).convert('RGB')

def grade_image(img, style="muted"):
    # Convert to float numpy array
    arr = np.array(img, dtype=np.float32) / 255.0
    
    if style == "muted":
        # 1. Lift deep blacks (fade shadows from 0.0 to 0.12)
        arr = arr * 0.88 + 0.10
        # 2. Boost overall brightness slightly
        arr = np.power(arr, 0.88)
        arr = np.clip(arr * 255.0, 0, 255).astype(np.uint8)
        res = Image.fromarray(arr)
        # 3. Desaturate harsh colors to match ref's 20 saturation
        enh_col = ImageEnhance.Color(res)
        res = enh_col.enhance(0.55) # Lower saturation by 45%
        # 4. Soften contrast
        enh_con = ImageEnhance.Contrast(res)
        res = enh_con.enhance(0.92)
        return res
        
    elif style == "bw":
        # Elegant black and white
        gray = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2GRAY)
        # Film S-curve for rich B&W tones
        table = np.array([int(((i / 255.0) ** 0.95) * 240 + 10) for i in range(256)], dtype=np.uint8)
        gray = cv2.LUT(gray, table)
        bw_rgb = cv2.cvtColor(gray, cv2.COLOR_GRAY2RGB)
        return Image.fromarray(bw_rgb)
        
    elif style == "warm":
        # Soft warm film tone
        arr = arr * 0.90 + 0.08
        arr = np.power(arr, 0.92)
        arr = np.clip(arr * 255.0, 0, 255).astype(np.uint8)
        res = Image.fromarray(arr)
        enh_col = ImageEnhance.Color(res)
        res = enh_col.enhance(0.70)
        # Warm tint (slightly boost red/yellow)
        r, g, b = res.split()
        r = r.point(lambda i: min(255, int(i * 1.03)))
        b = b.point(lambda i: int(i * 0.96))
        return Image.merge('RGB', (r, g, b))
        
    return img

def build_card(style="muted", photo_w=380):
    card = Image.new('RGB', (CARD_W, CARD_H), (252, 250, 246))
    draw = ImageDraw.Draw(card)
    
    b_graded = grade_image(im_b_raw, style=style)
    c_graded = grade_image(im_c_raw, style=style)
    
    # Calculate heights keeping 100% full uncropped aspect ratios
    hb = int(photo_w * b_graded.height / b_graded.width)
    hc = int(photo_w * c_graded.height / c_graded.width)
    
    b_scaled = b_graded.resize((photo_w, hb), Image.Resampling.LANCZOS)
    c_scaled = c_graded.resize((photo_w, hc), Image.Resampling.LANCZOS)
    
    gap = 16
    total_h = hb + hc + gap
    
    # Centered placement with generous breathing room (like ref)
    start_x = (CARD_W - photo_w) // 2
    start_y = (CARD_H - (total_h + 180)) // 2 - 30
    
    card.paste(b_scaled, (start_x, start_y))
    card.paste(c_scaled, (start_x, start_y + hb + gap))
    
    border_col = (226, 222, 216)
    draw.rectangle((start_x - 1, start_y - 1, start_x + photo_w, start_y + hb), outline=border_col, width=1)
    draw.rectangle((start_x - 1, start_y + hb + gap - 1, start_x + photo_w, start_y + total_h), outline=border_col, width=1)
    
    # Typography
    font_path = 'tools/fonts/GowunDodum-Regular.ttf'
    f_names = ImageFont.truetype(font_path, 30)
    f_date = ImageFont.truetype(font_path, 23)
    f_time = ImageFont.truetype(font_path, 21)
    ink = (55, 52, 50)
    
    def draw_c(y, text, font, letter_spacing=2):
        spaced = '  '.join(list(text))
        bbox = draw.textbbox((0, 0), spaced, font=font)
        tw = bbox[2] - bbox[0]
        draw.text(((CARD_W - tw) // 2, y), spaced, font=font, fill=ink)
        
    text_y = start_y + total_h + 90
    draw_c(text_y, 'SANGHYUN & GAGYEONG', f_names)
    draw_c(text_y + 52, 'FEBRUARY 13, 2027', f_date)
    draw_c(text_y + 98, '12:10 PM', f_time)
    
    return card

def make_mockup(card_img, out_path):
    mw, mh = 1600, 2000
    mockup = Image.new('RGB', (mw, mh), (40, 43, 46))
    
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
    mockup.save(out_path, quality=95)

if __name__ == '__main__':
    os.makedirs('output/tone_comparison', exist_ok=True)
    
    # 1. Soft Muted Tone (Desaturated + lifted shadows)
    c_muted = build_card('muted', photo_w=380)
    c_muted.save('output/tone_comparison/card_muted.png')
    make_mockup(c_muted, 'output/tone_comparison/mockup_muted.jpg')
    
    # 2. Black & White Tone
    c_bw = build_card('bw', photo_w=380)
    c_bw.save('output/tone_comparison/card_bw.png')
    make_mockup(c_bw, 'output/tone_comparison/mockup_bw.jpg')
    
    # 3. Warm Natural Film Tone
    c_warm = build_card('warm', photo_w=380)
    c_warm.save('output/tone_comparison/card_warm.png')
    make_mockup(c_warm, 'output/tone_comparison/mockup_warm.jpg')
    
    # 4. Comparison board (3 cards side by side)
    comp_w, comp_h = 2400, 1100
    comp = Image.new('RGB', (comp_w, comp_h), (35, 37, 40))
    h_small = 900
    w_small = int(CARD_W * h_small / CARD_H)
    
    c1 = c_muted.resize((w_small, h_small), Image.Resampling.LANCZOS)
    c2 = c_bw.resize((w_small, h_small), Image.Resampling.LANCZOS)
    c3 = c_warm.resize((w_small, h_small), Image.Resampling.LANCZOS)
    
    gap = 90
    total = w_small * 3 + gap * 2
    sx = (comp_w - total) // 2
    sy = (comp_h - h_small) // 2 + 20
    
    comp.paste(c1, (sx, sy))
    comp.paste(c2, (sx + w_small + gap, sy))
    comp.paste(c3, (sx + (w_small + gap)*2, sy))
    
    cdraw = ImageDraw.Draw(comp)
    f_label = ImageFont.truetype('tools/fonts/GowunDodum-Regular.ttf', 26)
    cdraw.text((sx + 60, sy - 50), '1. 소프트 뮤트 톤 (추천)', font=f_label, fill=(230, 225, 218))
    cdraw.text((sx + w_small + gap + 100, sy - 50), '2. 클래식 흑백', font=f_label, fill=(230, 225, 218))
    cdraw.text((sx + (w_small + gap)*2 + 70, sy - 50), '3. 내추럴 웜필름', font=f_label, fill=(230, 225, 218))
    
    comp.save('output/tone_comparison/tone_comparison_board.jpg', quality=95)
    print('All tone variations created successfully!')

