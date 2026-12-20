from PIL import Image, ImageOps
src = "/Users/arisussman/Downloads/Sussman headshot 2020.jpg"
im = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
# 4:5 portrait centered on the subject (center x ~1805 in the 3600-wide original)
top, h = 200, 2200
w = int(h * 4 / 5)
cx = 1805
left = max(0, min(im.width - w, cx - w // 2))
crop = im.crop((left, top, left + w, top + h)).resize((880, 1100), Image.LANCZOS)
crop.save("/Users/arisussman/jewish-growth-partners/ari.jpg", "JPEG", quality=82, optimize=True, progressive=True)
print(left, top, w, h)
