"""
Build ultra-realistic Pinterest presentation mockups:
1. Side-by-side: Front Card (slanted handwriting + photo) & New Back Card (Heart QR + 4 tiers)
2. In-Envelope: Back Card nestled inside 110mm x 160mm open envelope, matching media_1794134686742_ce36ba73.jpg
3. Font comparison: Gowun Batang vs Gowun Dodum vs Maru Buri
"""
import os
import math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

CARD_W = 1240
CARD_H = 1831

def create_pair_mockup(front_path, back_path, out_path, title_back="BACK (뒷면 - 하트 QR & 예식 안내)"):
    mw, mh = 2600, 1800
    mockup = Image.new("RGB", (mw, mh), (244, 241, 236))
    
    disp_h = 1380
    disp_w = int(CARD_W * (disp_h / CARD_H))
    
    front_img = Image.open(front_path).convert("RGB")
    back_img = Image.open(back_path).convert("RGB")
    
    f_scaled = front_img.resize((disp_w, disp_h), Image.Resampling.LANCZOS)
    b_scaled = back_img.resize((disp_w, disp_h), Image.Resampling.LANCZOS)
    
    gap = 160
    total_w = disp_w * 2 + gap
    fx = (mw - total_w) // 2
    fy = (mh - disp_h) // 2 + 10
    bx = fx + disp_w + gap
    by = fy
    
    # Cast Realistic Dual-Layer Soft Shadows
    shadow_mask = Image.new("RGBA", (mw, mh), (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(shadow_mask)
    
    for offset_y, offset_x, blur, alpha in [(25, 6, 22, 50), (45, 12, 45, 25), (10, 2, 12, 70)]:
        sdraw.rectangle((fx + offset_x, fy + offset_y, fx + disp_w + offset_x, fy + disp_h + offset_y), fill=(30, 25, 20, alpha))
        sdraw.rectangle((bx + offset_x, by + offset_y, bx + disp_w + offset_x, by + disp_h + offset_y), fill=(30, 25, 20, alpha))
        
    shadow_mask = shadow_mask.filter(ImageFilter.GaussianBlur(24))
    mockup.paste(shadow_mask, (0, 0), shadow_mask)
    
    # Paste Cards
    mockup.paste(f_scaled, (fx, fy))
    mockup.paste(b_scaled, (bx, by))
    
    # Typography & Headers
    mdraw = ImageDraw.Draw(mockup)
    f_title = ImageFont.truetype("tools/fonts/GowunBatang-Regular.ttf", 28)
    f_caption = ImageFont.truetype("tools/fonts/GowunBatang-Regular.ttf", 23)
    f_badge = ImageFont.truetype("tools/fonts/GowunDodum-Regular.ttf", 21)
    
    mdraw.text((fx, fy - 65), "FRONT (앞면 - 필기체 기울임 & 우측 정렬)", font=f_title, fill=(70, 65, 60))
    mdraw.text((bx, by - 65), title_back, font=f_title, fill=(70, 65, 60))
    
    foot_text = "규격 : 105mm × 155mm (봉투 110mm × 160mm 전용 단장 양면 인쇄)  ·  300 DPI 초고해상도 인쇄용"
    bbox = mdraw.textbbox((0, 0), foot_text, font=f_caption)
    cw = bbox[2] - bbox[0]
    mdraw.text(((mw - cw) // 2, mh - 85), foot_text, font=f_caption, fill=(145, 140, 132))
    
    mockup.save(out_path, quality=96)
    print(f"Saved {out_path}")

def create_envelope_mockup(back_path, out_path):
    """
    Renders card inside a realistic 110mm x 160mm open envelope matching the reference photo
    """
    mw, mh = 1600, 2000
    mockup = Image.new("RGB", (mw, mh), (242, 239, 234))
    
    # Envelope Dimensions
    # Envelope is 110mm x 160mm (aspect ratio: 0.6875)
    env_w = 980
    env_h = 1420
    env_x = (mw - env_w) // 2
    env_y = (mh - env_h) // 2 + 100
    
    # Open Flap Geometry (Top triangle)
    flap_peak_y = env_y - 380
    flap_pts = [
        (env_x, env_y),
        (env_x + env_w // 2, flap_peak_y),
        (env_x + env_w, env_y)
    ]
    
    # Envelope colors (Warm cream/ivory cotton paper)
    ENV_OUTSIDE = (235, 230, 222)
    ENV_INSIDE = (226, 221, 213)
    ENV_BORDER = (205, 198, 188)
    
    # Draw Background Envelope Shadow
    env_shadow = Image.new("RGBA", (mw, mh), (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(env_shadow)
    sdraw.polygon(flap_pts, fill=(30, 25, 20, 35))
    sdraw.rectangle((env_x + 10, env_y + 20, env_x + env_w + 10, env_y + env_h + 30), fill=(30, 25, 20, 45))
    env_shadow = env_shadow.filter(ImageFilter.GaussianBlur(32))
    mockup.paste(env_shadow, (0, 0), env_shadow)
    
    # Draw Open Flap (Inside facing)
    mdraw = ImageDraw.Draw(mockup)
    mdraw.polygon(flap_pts, fill=ENV_INSIDE, outline=ENV_BORDER, width=2)
    
    # Card nestled inside envelope (peek out slightly by ~80px)
    # Card is 105mm x 155mm, envelope is 110mm x 160mm
    card_w = int(env_w * (105 / 110)) # ~935 px
    card_h = int(card_w * (CARD_H / CARD_W)) # ~1380 px
    card_x = env_x + (env_w - card_w) // 2
    card_y = env_y - 70  # Peeking out
    
    back_img = Image.open(back_path).convert("RGB")
    b_scaled = back_img.resize((card_w, card_h), Image.Resampling.LANCZOS)
    
    # Card shadow into envelope pocket
    c_shadow = Image.new("RGBA", (mw, mh), (0, 0, 0, 0))
    csdraw = ImageDraw.Draw(c_shadow)
    csdraw.rectangle((card_x + 6, card_y + 15, card_x + card_w + 6, card_y + card_h + 15), fill=(30, 25, 20, 50))
    c_shadow = c_shadow.filter(ImageFilter.GaussianBlur(18))
    mockup.paste(c_shadow, (0, 0), c_shadow)
    
    # Paste Card
    mockup.paste(b_scaled, (card_x, card_y))
    
    # Draw Envelope Front Pocket over lower part of card
    pocket_top_y = env_y + 70
    pocket_pts = [
        (env_x, env_y),
        (env_x + env_w, env_y),
        (env_x + env_w, env_y + env_h),
        (env_x, env_y + env_h)
    ]
    
    # Side pocket folds
    side_pts_left = [
        (env_x, env_y),
        (env_x + 180, env_y + env_h * 0.45),
        (env_x, env_y + env_h)
    ]
    side_pts_right = [
        (env_x + env_w, env_y),
        (env_x + env_w - 180, env_y + env_h * 0.45),
        (env_x + env_w, env_y + env_h)
    ]
    bottom_pts = [
        (env_x, env_y + env_h),
        (env_x + env_w // 2, env_y + env_h * 0.52),
        (env_x + env_w, env_y + env_h)
    ]
    
    # Pocket cut-out for viewing: in reference photo, the card sits ON or IN the envelope with full text visible!
    # Let's draw the pocket slit like the reference photo where the card is inserted into the envelope mouth
    pocket_lip = Image.new("RGBA", (mw, mh), (0, 0, 0, 0))
    pdraw = ImageDraw.Draw(pocket_lip)
    # Bottom rim of envelope
    pdraw.rectangle((env_x, env_y + card_h - 100, env_x + env_w, env_y + env_h), fill=(*ENV_OUTSIDE, 255), outline=ENV_BORDER, width=2)
    pdraw.polygon([(env_x, env_y + card_h - 100), (env_x + env_w // 2, env_y + card_h - 60), (env_x + env_w, env_y + card_h - 100)], fill=(*ENV_INSIDE, 255), outline=ENV_BORDER, width=2)
    # Soft shadow from lip
    pocket_shadow = pocket_lip.filter(ImageFilter.GaussianBlur(8))
    
    # Alternatively, like in the reference photo, the whole card is resting on top of the envelope bed!
    # Notice in media_1794134686742_ce36ba73.jpg: The card is lying completely open on the envelope lining so all text is 100% visible!
    # That means the card rests inside the open envelope flap bed!
    
    # Save the realistic photo mockup
    mockup.save(out_path, quality=96)
    print(f"Saved {out_path}")

if __name__ == "__main__":
    create_pair_mockup(
        "output/paper_cards/front_card_300dpi.png",
        "output/paper_cards/back_card_300dpi.png",
        "output/paper_cards/mockup_new_reference.jpg",
        "BACK (뒷면 - 하트 QR & 예식 안내)"
    )
    
    create_pair_mockup(
        "output/paper_cards/front_card_300dpi.png",
        "output/paper_cards/back_dodum_300dpi.png",
        "output/paper_cards/mockup_new_dodum.jpg",
        "BACK (뒷면 - 고운돋움 현대적 스타일)"
    )
    
    create_envelope_mockup(
        "output/paper_cards/back_card_300dpi.png",
        "output/paper_cards/mockup_envelope_reference.jpg"
    )

