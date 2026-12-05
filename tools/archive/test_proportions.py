"""
Generate 3 variations to diagnose and solve the aesthetic issue:
1. Variation A: Super-compact uncropped mini strip (w=280px, maximizing paper margins)
2. Variation B: Reference exact ratio (4:5 squarish like the reference photo booth strip)
3. Variation C: Moderate compact uncropped (w=320px) with generous letter spacing
"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import numpy as np
import os

CARD_W = 1240
CARD_H = 1831

p_couple = 'C:/Users/pshyu/.gemini/antigravity/brain/90308072-c840-4aae-9a8e-acf47a12716f/.user_uploaded/media_1794136564258_a1e331f1.jpg'
p_bouquet = 'C:/Users/pshyu/.gemini/antigravity/brain/90308072-c840-4aae-9a8e-acf47a12716f/.user_uploaded/media_1794136574815_89771ac9.jpg'

im_c_raw = Image.open(p_couple).convert('RGB')
im_b_raw = Image.open(p_bouquet).convert('RGB')

def grade_warm(img):
    arr = np.array(img, dtype=np.float32) / 255.0
    arr = arr * 0.90 + 0.08
    arr = np.power(arr, 0.92)
    arr = np.clip(arr * 255.0, 0, 255).astype(np.uint8)
    res = Image.fromarray(arr)
    enh_col = ImageEnhance.Color(res)
    res = enh_col.enhance(0.70)
    r, g, b = res.split()
    r = r.point(lambda i: min(255, int(i * 1.035)))
    b = b.point(lambda i: int(i * 0.955))
    return Image.merge('RGB', (r, g, b))

b_graded = grade_warm(im_b_raw)
c_graded = grade_warm(im_c_raw)

# ---------------------------------------------------------
# VARIATION 1: SUPER-COMPACT (w = 280px, Uncropped)
# ---------------------------------------------------------
def make_v1():
    card = Image.new('RGB', (CARD_W, CARD_H), (252, 250, 246))
    draw = ImageDraw.Draw(card)
    pw = 290
    hb = int(pw * b_graded.height / b_graded.width) # ~386
    hc = int(pw * c_graded.height / c_graded.width) # ~435
    b_s = b_graded.resize((pw, hb), Image.Resampling.LANCZOS)
    c_s = c_graded.resize((pw, hc), Image.Resampling.LANCZOS)
    gap = 14
    total_h = hb + hc + gap
    
    sx = (CARD_W - pw) // 2
    sy = (CARD_H - (total_h + 200)) // 2 - 20
    
    card.paste(b_s, (sx, sy))
    card.paste(c_s, (sx, sy + hb + gap))
    
    draw.rectangle((sx - 1, sy - 1, sx + pw, sy + hb), outline=(226, 222, 216), width=1)
    draw.rectangle((sx - 1, sy + hb + gap - 1, sx + pw, sy + total_h), outline=(226, 222, 216), width=1)
    
    font_path = 'tools/fonts/GowunDodum-Regular.ttf'
    f_names = ImageFont.truetype(font_path, 28)
    f_date = ImageFont.truetype(font_path, 21)
    f_time = ImageFont.truetype(font_path, 19)
    ink = (55, 52, 50)
    
    def draw_c(y, text, font):
        spaced = '  '.join(list(text))
        bbox = draw.textbbox((0, 0), spaced, font=font)
        tw = bbox[2] - bbox[0]
        draw.text(((CARD_W - tw) // 2, y), spaced, font=font, fill=ink)
        
    ty = sy + total_h + 100
    draw_c(ty, 'SANGHYUN & GAGYEONG', f_names)
    draw_c(ty + 50, 'FEBRUARY 13, 2027', f_date)
    draw_c(ty + 95, '12:10 PM', f_time)
    return card

# ---------------------------------------------------------
# VARIATION 2: SQUARISH STRIP (Like the reference photo)
# ---------------------------------------------------------
def make_v2():
    card = Image.new('RGB', (CARD_W, CARD_H), (252, 250, 246))
    draw = ImageDraw.Draw(card)
    pw = 340
    # In reference, photos are roughly 4:5 squarish
    ph = int(pw * 1.15) # 390px each
    
    # Crop bouquet to 4:5 center
    bw, bh = b_graded.size
    crop_b = b_graded.crop((0, int(bh*0.15), bw, int(bh*0.15 + bw*1.15)))
    b_s = crop_b.resize((pw, ph), Image.Resampling.LANCZOS)
    
    # Crop couple to 4:5 (waist-up + smile like reference!)
    cw, ch = c_graded.size
    crop_c = c_graded.crop((0, int(ch*0.35), cw, int(ch*0.35 + cw*1.15)))
    c_s = crop_c.resize((pw, ph), Image.Resampling.LANCZOS)
    
    gap = 14
    total_h = ph * 2 + gap
    sx = (CARD_W - pw) // 2
    sy = (CARD_H - (total_h + 200)) // 2 - 20
    
    card.paste(b_s, (sx, sy))
    card.paste(c_s, (sx, sy + ph + gap))
    
    draw.rectangle((sx - 1, sy - 1, sx + pw, sy + ph), outline=(226, 222, 216), width=1)
    draw.rectangle((sx - 1, sy + ph + gap - 1, sx + pw, sy + total_h), outline=(226, 222, 216), width=1)
    
    font_path = 'tools/fonts/GowunDodum-Regular.ttf'
    f_names = ImageFont.truetype(font_path, 29)
    f_date = ImageFont.truetype(font_path, 22)
    f_time = ImageFont.truetype(font_path, 20)
    ink = (55, 52, 50)
    
    def draw_c(y, text, font):
        spaced = '  '.join(list(text))
        bbox = draw.textbbox((0, 0), spaced, font=font)
        tw = bbox[2] - bbox[0]
        draw.text(((CARD_W - tw) // 2, y), spaced, font=font, fill=ink)
        
    ty = sy + total_h + 95
    draw_c(ty, 'SANGHYUN & GAGYEONG', f_names)
    draw_c(ty + 50, 'FEBRUARY 13, 2027', f_date)
    draw_c(ty + 95, '12:10 PM', f_time)
    return card

# ---------------------------------------------------------
# VARIATION 3: POLAROID SINGLE (Aesthetic Single photo with slanted font)
# ---------------------------------------------------------
def make_v3():
    # As an option: Medium compact uncropped (w=330px)
    card = Image.new('RGB', (CARD_W, CARD_H), (252, 250, 246))
    draw = ImageDraw.Draw(card)
    pw = 330
    hb = int(pw * b_graded.height / b_graded.width)
    hc = int(pw * c_graded.height / c_graded.width)
    b_s = b_graded.resize((pw, hb), Image.Resampling.LANCZOS)
    c_s = c_graded.resize((pw, hc), Image.Resampling.LANCZOS)
    gap = 14
    total_h = hb + hc + gap
    
    sx = (CARD_W - pw) // 2
    sy = (CARD_H - (total_h + 200)) // 2 - 20
    
    card.paste(b_s, (sx, sy))
    card.paste(c_s, (sx, sy + hb + gap))
    
    draw.rectangle((sx - 1, sy - 1, sx + pw, sy + hb), outline=(226, 222, 216), width=1)
    draw.rectangle((sx - 1, sy + hb + gap - 1, sx + pw, sy + total_h), outline=(226, 222, 216), width=1)
    
    font_path = 'tools/fonts/GowunDodum-Regular.ttf'
    f_names = ImageFont.truetype(font_path, 29)
    f_date = ImageFont.truetype(font_path, 22)
    f_time = ImageFont.truetype(font_path, 20)
    ink = (55, 52, 50)
    
    def draw_c(y, text, font):
        spaced = '  '.join(list(text))
        bbox = draw.textbbox((0, 0), spaced, font=font)
        tw = bbox[2] - bbox[0]
        draw.text(((CARD_W - tw) // 2, y), spaced, font=font, fill=ink)
        
    ty = sy + total_h + 95
    draw_c(ty, 'SANGHYUN & GAGYEONG', f_names)
    draw_c(ty + 50, 'FEBRUARY 13, 2027', f_date)
    draw_c(ty + 95, '12:10 PM', f_time)
    return card

card_v1 = make_v1()
card_v2 = make_v2()
card_v3 = make_v3()

# Create visual comparison board
comp_w, comp_h = 2400, 1100
comp = Image.new('RGB', (comp_w, comp_h), (35, 37, 40))
h_small = 900
w_small = int(CARD_W * h_small / CARD_H)

c1 = card_v1.resize((w_small, h_small), Image.Resampling.LANCZOS)
c2 = card_v2.resize((w_small, h_small), Image.Resampling.LANCZOS)
c3 = card_v3.resize((w_small, h_small), Image.Resampling.LANCZOS)

gap = 90
total = w_small * 3 + gap * 2
sx = (comp_w - total) // 2
sy = (comp_h - h_small) // 2 + 20

comp.paste(c1, (sx, sy))
comp.paste(c2, (sx + w_small + gap, sy))
comp.paste(c3, (sx + (w_small + gap)*2, sy))

cdraw = ImageDraw.Draw(comp)
f_label = ImageFont.truetype('tools/fonts/GowunDodum-Regular.ttf', 24)
cdraw.text((sx + 20, sy - 50), 'A. 초소형 무크롭 (폭 290px / 여백 극대화)', font=f_label, fill=(230, 225, 218))
cdraw.text((sx + w_small + gap + 30, sy - 50), 'B. 레퍼런스 정비율 (4:5 정방형 포토스트립)', font=f_label, fill=(230, 225, 218))
cdraw.text((sx + (w_small + gap)*2 + 30, sy - 50), 'C. 중간 콤팩트 무크롭 (폭 330px)', font=f_label, fill=(230, 225, 218))

os.makedirs('output/aesthetic_diagnosis', exist_ok=True)
comp.save('output/aesthetic_diagnosis/proportions_comparison.jpg', quality=95)

card_v1.save('output/aesthetic_diagnosis/card_A_mini.png')
card_v2.save('output/aesthetic_diagnosis/card_B_ref_ratio.png')
card_v3.save('output/aesthetic_diagnosis/card_C_mid.png')

print('Comparison board created!')

