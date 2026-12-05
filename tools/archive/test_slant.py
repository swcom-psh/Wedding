"""
Test italic / shear transform on handwriting text and right alignment under photo.
"""
from PIL import Image, ImageDraw, ImageFont, ImageTransform
import math

def draw_slanted_text(canvas, text, font, fill, x, y, slant_deg=14, align="left"):
    # Render text onto transparent image
    # Measure text bounding box
    dummy = Image.new("RGBA", (10, 10))
    ddraw = ImageDraw.Draw(dummy)
    bbox = ddraw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    
    pad = 20
    txt_im = Image.new("RGBA", (tw + pad * 2, th + pad * 2), (0, 0, 0, 0))
    tdraw = ImageDraw.Draw(txt_im)
    tdraw.text((pad - bbox[0], pad - bbox[1]), text, font=font, fill=fill)
    
    # Slant using affine transformation: x' = x + y * tan(slant)
    # PIL affine matrix is: (a, b, c, d, e, f) mapping output (x, y) to input:
    # x_in = a*x_out + b*y_out + c
    # y_in = d*x_out + e*y_out + f
    # For forward shear x' = x + y*s, inverse is x = x' - y'*s
    s = math.tan(math.radians(slant_deg))
    shear_w = int(th * abs(s)) + 10
    out_w = txt_im.width + shear_w
    out_h = txt_im.height
    
    # We shear to the right: top moves right relative to bottom, or bottom moves left
    # Standard italic slants rightward: characters lean forward.
    # So top (y=0) has higher x than bottom (y=h).
    # x_in = x_out + (y_out - h/2) * s
    matrix = (1, s, -pad * s, 0, 1, 0)
    slanted = txt_im.transform((out_w, out_h), Image.Transform.AFFINE, matrix, resample=Image.Resampling.BILINEAR)
    
    # Determine placement
    if align == "right":
        # x is right edge
        actual_x = x - out_w + pad
    elif align == "center":
        actual_x = x - out_w // 2
    else:
        actual_x = x - pad
        
    canvas.paste(slanted, (actual_x, y - pad), slanted)
    return out_w - pad * 2

print("Slanted text helper ready")

