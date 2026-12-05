"""
Generate the exact Front card matching user's new reference photo:
- Asymmetric handwritten date above photo top-left: '13 Feb, 2027'
- Centered vibrant color photo (02.jpg Okinawa street)
- Bottom: 'from' + 'Sanghyun and Gagyeong'
- Plus matching Envelope design & Side-by-side Mockup
"""
import os
import random
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
import qrcode

CARD_W = 1240  # 105mm at 300 DPI
CARD_H = 1831  # 155mm at 300 DPI

# Colors
BG_WARM = (250, 248, 244)
INK_DARK = (42, 40, 38)
INK_MED = (90, 85, 80)
INK_LIGHT = (145, 140, 134)
BORDER_COL = (222, 218, 212)

def make_paper_texture(w, h, base_color=BG_WARM):
    base = Image.new("RGB", (w, h), base_color)
    noise = Image.new("L", (w // 2, h // 2))
    noise_data = [random.randint(122, 134) for _ in range((w // 2) * (h // 2))]
    noise.putdata(noise_data)
    noise = noise.resize((w, h), Image.Resampling.BILINEAR)
    grain = Image.merge("RGB", (noise, noise, noise))
    return Image.blend(base, grain, 0.03)

def build_front_ref_style(font_family="inkfree"):
    card = make_paper_texture(CARD_W, CARD_H)
    draw = ImageDraw.Draw(card)
    
    # 1. Photo Dimensions & Position (Centered with generous margins)
    photo_w = 720
    photo_h = 1000
    px = (CARD_W - photo_w) // 2
    py = 280
    
    im = Image.open("img/gallery/02.jpg").convert("RGB")
    tgt_ratio = photo_w / photo_h
    crop_h = int(im.width / tgt_ratio)
    top_y = 50
    im_cropped = im.crop((0, top_y, im.width, top_y + crop_h))
    photo = im_cropped.resize((photo_w, photo_h), Image.Resampling.LANCZOS)
    
    # Enhance vibrance slightly for print
    enh = ImageEnhance.Contrast(photo)
    photo = enh.enhance(1.04)
    enh = ImageEnhance.Color(photo)
    photo = enh.enhance(1.02)
    
    card.paste(photo, (px, py))
    # Ultra-subtle border edge
    draw.rectangle((px - 1, py - 1, px + photo_w, py + photo_h), outline=BORDER_COL, width=1)
    
    # 2. Font selection
    if font_family == "inkfree":
        f_date = ImageFont.truetype("C:/Windows/Fonts/Inkfree.ttf", 40)
        f_names = ImageFont.truetype("C:/Windows/Fonts/Inkfree.ttf", 48)
        f_from = ImageFont.truetype("C:/Windows/Fonts/Inkfree.ttf", 28)
    elif font_family == "segoe":
        f_date = ImageFont.truetype("C:/Windows/Fonts/segoesc.ttf", 36)
        f_names = ImageFont.truetype("C:/Windows/Fonts/segoesc.ttf", 42)
        f_from = ImageFont.truetype("C:/Windows/Fonts/segoesc.ttf", 26)
    else:
        # KCC Eunyoung
        f_date = ImageFont.truetype("tools/fonts/pinterest/KCCEunyoung.ttf", 46)
        f_names = ImageFont.truetype("tools/fonts/pinterest/KCCEunyoung.ttf", 54)
        f_from = ImageFont.truetype("tools/fonts/pinterest/KCCEunyoung.ttf", 32)
        
    # 3. Top-left Date: '13 Feb, 2027'
    date_text = "13 Feb, 2027"
    draw.text((px + 4, py - 65), date_text, font=f_date, fill=INK_DARK)
    
    # 4. Bottom: 'from' and 'Sanghyun and Gagyeong'
    names_text = "Sanghyun and Gagyeong"
    bbox_names = draw.textbbox((0, 0), names_text, font=f_names)
    nw = bbox_names[2] - bbox_names[0]
    names_x = (CARD_W - nw) // 2
    names_y = py + photo_h + 100
    
    draw.text((names_x, names_y), names_text, font=f_names, fill=INK_DARK)
    
    # 'from' tag above the bride's name (right-aligned area)
    from_x = names_x + nw - 105
    from_y = names_y - 36
    draw.text((from_x, from_y), "from", font=f_from, fill=INK_MED)
    
    return card

# -------------------------------------------------------------
# MATCHING ENVELOPE DESIGN (As shown in reference on the left)
# -------------------------------------------------------------
def build_envelope_flap():
    # 110mm x 160mm Envelope Flap preview
    env_w = int(160 / 25.4 * 300)  # 1890 px
    env_h = int(110 / 25.4 * 300)  # 1299 px
    
    env = make_paper_texture(env_w, env_h, base_color=(252, 250, 247))
    draw = ImageDraw.Draw(env)
    
    # Draw geometric V-flap outline
    flap_tip_y = int(env_h * 0.58)
    draw.polygon([(0, 0), (env_w, 0), (env_w // 2, flap_tip_y)], fill=(248, 246, 241), outline=BORDER_COL)
    
    # Flap stamp text
    f_env_title = ImageFont.truetype("C:/Windows/Fonts/georgia.ttf", 34)
    f_env_date = ImageFont.truetype("C:/Windows/Fonts/georgia.ttf", 26)
    
    # Centered on the flap
    cy = int(flap_tip_y * 0.42)
    
    def draw_env_center(text, y, font, fill=INK_DARK, letter_spacing=5):
        widths = []
        for ch in text:
            bb = draw.textbbox((0, 0), ch, font=font)
            widths.append(bb[2] - bb[0])
        total_w = sum(widths) + letter_spacing * (len(text) - 1)
        cur_x = (env_w - total_w) // 2
        for i, ch in enumerate(text):
            draw.text((cur_x, y), ch, font=font, fill=fill)
            cur_x += widths[i] + letter_spacing
            
    draw_env_center("PARK SANGHYUN", cy - 55, f_env_title, fill=INK_DARK, letter_spacing=5)
    draw_env_center("LEE GAGYEONG", cy, f_env_title, fill=INK_DARK, letter_spacing=5)
    draw_env_center("2027 / 02 / 13  12:10 PM", cy + 60, f_env_date, fill=INK_MED, letter_spacing=3)
    
    return env

# -------------------------------------------------------------
# REALISTIC MOCKUP: ENVELOPE + FRONT CARD + BACK CARD
# -------------------------------------------------------------
def make_full_stationery_mockup(front_card, back_card):
    mw, mh = 2600, 1750
    mockup = Image.new("RGB", (mw, mh), (242, 239, 234))
    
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
    
    mdraw.text((fx, fy - 65), "FRONT (앞면 - 새 레퍼런스 스타일)", font=f_spec, fill=INK_MED)
    mdraw.text((bx, by - 65), "BACK (뒷면)", font=f_spec, fill=INK_MED)
    
    f_foot = ImageFont.truetype("tools/fonts/GowunBatang-Regular.ttf", 24)
    caption = "규격 : 105mm × 155mm (110mm × 160mm 봉투 맞춤 엽서형 1장)"
    bbox = mdraw.textbbox((0, 0), caption, font=f_foot)
    cw = bbox[2] - bbox[0]
    mdraw.text(((mw - cw) // 2, mh - 90), caption, font=f_foot, fill=INK_LIGHT)
    
    return mockup

if __name__ == "__main__":
    from build_paper_cards import build_back
    
    print("1. Generating Front Card (Reference Style, Ink Free font)...")
    front_ink = build_front_ref_style("inkfree")
    front_ink.save("output/paper_cards/front_card_300dpi.png")
    
    print("2. Generating Front Card (Reference Style, Segoe Script font)...")
    front_segoe = build_front_ref_style("segoe")
    front_segoe.save("output/paper_cards/front_card_segoe_300dpi.png")
    
    print("3. Generating Back Card (Gowun Batang)...")
    back_gowun = build_back("gowun")
    back_gowun.save("output/paper_cards/back_card_300dpi.png")
    
    print("4. Creating Stationery Mockup (Front & Back)...")
    mockup = make_full_stationery_mockup(front_ink, back_gowun)
    mockup.save("output/paper_cards/mockup_new_reference.jpg", quality=96)
    
    mockup_segoe = make_full_stationery_mockup(front_segoe, back_gowun)
    mockup_segoe.save("output/paper_cards/mockup_new_reference_segoe.jpg", quality=96)
    
    print("Done generating updated reference cards!")

