"""
Test crops of Image 2 (Bouquet) and Image 3 (Couple) for the two-photo collage
"""
from PIL import Image, ImageEnhance
import os

p2 = 'C:/Users/pshyu/.gemini/antigravity/brain/90308072-c840-4aae-9a8e-acf47a12716f/.user_uploaded/media_1794134970114_11f002e9.jpg'
p3 = 'C:/Users/pshyu/.gemini/antigravity/brain/90308072-c840-4aae-9a8e-acf47a12716f/.user_uploaded/media_1794134993947_c1e4afa5.jpg'

im_bouquet = Image.open(p2).convert('RGB')
im_couple = Image.open(p3).convert('RGB')

print("Bouquet size:", im_bouquet.size) # (768, 1024)
print("Couple size:", im_couple.size)   # (682, 1024)

# 1. BOUQUET CROPS
# Focus on the vivid pink roses and baby's breath
# Bouquet is roughly in center-lower area: x: 100..700, y: 320..950
bw, bh = im_bouquet.size
# Target aspect ratio for each photo in the collage:
# In the reference card, each photo has an aspect ratio around 3:4 (w:h ~ 0.75) or 4:5
crop_b1 = im_bouquet.crop((int(bw * 0.12), int(bh * 0.32), int(bw * 0.88), int(bh * 0.96)))
crop_b1.save("output/test_crop_bouquet_tight.jpg", quality=95)

# A slightly wider atmospheric crop including sunlight and door
crop_b2 = im_bouquet.crop((int(bw * 0.05), int(bh * 0.25), int(bw * 0.95), int(bh * 0.98)))
crop_b2.save("output/test_crop_bouquet_wide.jpg", quality=95)

# 2. COUPLE CROPS
cw, ch = im_couple.size
# Couple waist-up / smiling portrait:
# Couple heads are around y: 440..550, bodies down to 750
# x: Groom is ~230..430, Bride is ~360..500
# Smiling upper body portrait:
crop_c1 = im_couple.crop((int(cw * 0.20), int(ch * 0.42), int(cw * 0.85), int(ch * 0.78)))
crop_c1.save("output/test_crop_couple_portrait.jpg", quality=95)

# Full body / knees-up:
crop_c2 = im_couple.crop((int(cw * 0.15), int(ch * 0.38), int(cw * 0.88), int(ch * 0.92)))
crop_c2.save("output/test_crop_couple_full.jpg", quality=95)

print("Crops saved successfully!")

