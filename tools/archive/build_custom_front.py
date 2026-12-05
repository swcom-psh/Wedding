"""
Generate front card matching user request:
- Photo: img/gallery/20.jpg (Black & White, lifting bride in grass field)
- Top-left above photo: '13 Feb, 2027' in handwriting font (like Image 3)
- Bottom below photo: Typography from Image 2
"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import math
import os

CARD_W = 1240  # 105mm at 300 DPI
CARD_H = 1831  # 155mm at 300 DPI

# Colors
BG_WARM = (252, 250, 246)
INK_DARK = (45, 42, 40)
INK_MED = (90, 85, 80)
BORDER_COL = (222, 218, 212)

def make_paper(w, h):
    return Image.new("RGB", (w, h), BG_WARM)

def process_photo_20(target_w=580, target_h=800, mode="bw"):
    im = Image.open("img/gallery/20.jpg").convert("RGB")
    # Crop to target ratio
    tgt_ratio = target_w / target_h
    # Original is 1067 x 1600 (ratio 0.6668)
    crop_h = int(im.width / tgt_ratio)
    top_y = int(im.height * 0.08)
    cropped = im.crop((0, top_y, im.width, top_y + crop_h))
    resized = cropped.resize((target_w, target_h), Image.Resampling.LANCZOS)
    
    if mode == "bw":
        # Convert to rich film black and white
        enh = ImageEnhance.Color(resized)
        bw = enh.enhance(0.0) # grayscale
        # S-curve contrast
        enh_con = ImageEnhance.Contrast(bw)
        bw = enh_con.enhance(1.08)
        enh_bri = ImageEnhance.Brightness(bw)
        bw = enh_bri.enhance(1.02)
        return bw
    return resized

def render_slanted_handwriting(text, font, fill=INK_DARK, slant_deg=10):
    dummy = Image.new('RGBA', (10, 10))
    d = ImageDraw.Draw(dummy)
    bb = d.textbbox((0, 0), text, font=font)
    tw = bb[2] - bb[0]
    th = bb[3] - bb[1]
    pad = 20
    im = Image.new('RGBA', (tw + pad * 2, th + pad * 2), (0, 0, 0, 0))
    idraw = ImageDraw.Draw(im)
    idraw.text((pad - bb[0], pad - bb[1]), text, font=font, fill=fill)
    
    s = math.tan(math.radians(slant_deg))
    out_w = im.width + int(im.height * s)
    out_h = im.height
    matrix = (1, s, -im.height * s, 0, 1, 0)
    slanted = im.transform((out_w, out_h), Image.Transform.AFFINE, matrix, resample=Image.Resampling.BILINEAR)
    vis_w = tw + int(th * s)
    return slanted, pad, vis_w, th

def build_front_card(bottom_style="names_time", photo_mode="bw"):
    card = make_paper(CARD_W, CARD_H)
    draw = ImageDraw.Draw(card)
    
    photo_w = 580
    photo_h = 800
    px = (CARD_W - photo_w) // 2  # 330
    py = 280
    
    # 1. Place Photo
    photo = process_photo_20(photo_w, photo_h, mode=photo_mode)
    card.paste(photo, (px, py))
    draw.rectangle((px - 1, py - 1, px + photo_w, py + photo_h), outline=BORDER_COL, width=1)
    
    # 2. Top-Left Handwriting Date (Image 3 style)
    # Aligned with left edge of photo px
    f_date_hw = ImageFont.truetype("C:/Windows/Fonts/Inkfree.ttf", 44)
    date_im, d_pad, d_vis_w, _ = render_slanted_handwriting("13 Feb, 2027", f_date_hw, INK_DARK, slant_deg=8)
    card.paste(date_im, (px - d_pad, py - 68 - d_pad), date_im)
    
    # 3. Bottom Typography (Image 2 style)
    font_path = "tools/fonts/GowunDodum-Regular.ttf"
    f_names = ImageFont.truetype(font_path, 34)
    f_sub1 = ImageFont.truetype(font_path, 25)
    f_sub2 = ImageFont.truetype(font_path, 23)
    
    def draw_centered_spaced(y, text, font, letter_spacing=2):
        spaced = '  '.join(list(text)) if letter_spacing > 0 else text
        bbox = draw.textbbox((0, 0), spaced, font=font)
        tw = bbox[2] - bbox[0]
        draw.text(((CARD_W - tw) // 2, y), spaced, font=font, fill=INK_DARK)
        
    start_ty = py + photo_h + 120
    
    if bottom_style == "names_time": # Date is already at top, so bottom has Names + Time
        draw_centered_spaced(start_ty, "SANGHYUN & GAGYEONG", f_names)
        draw_centered_spaced(start_ty + 64, "12:10 PM", f_sub1)
    elif bottom_style == "full_3lines": # Exact 3 lines from Image 2
        draw_centered_spaced(start_ty, "SANGHYUN & GAGYEONG", f_names)
        draw_centered_spaced(start_ty + 60, "FEBRUARY 13, 2027", f_sub1)
        draw_centered_spaced(start_ty + 112, "12:10 PM", f_sub2)
    elif bottom_style == "names_only":
        draw_centered_spaced(start_ty + 20, "SANGHYUN & GAGYEONG", f_names)
        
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
    mockup.save(out_path, quality=96)

if __name__ == "__main__":
    os.makedirs("output/paper_cards", exist_ok=True)
    
    # Primary: Option 1 (Date at top + Names & Time at bottom)
    card1 = build_front_card(bottom_style="names_time", photo_mode="bw")
    card1.save("output/paper_cards/front_custom_bw_300dpi.png")
    make_mockup(card1, "output/paper_cards/mockup_custom_front.jpg")
    
    # Secondary: Option 2 (Date at top + Full 3 lines at bottom)
    card2 = build_front_card(bottom_style="full_3lines", photo_mode="bw")
    card2.save("output/paper_cards/front_custom_full_300dpi.png")
    make_mockup(card2, "output/paper_cards/mockup_custom_full.jpg")
    
    print("Cards and mockups created successfully!")

