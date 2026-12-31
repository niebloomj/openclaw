from PIL import Image, ImageDraw, ImageFont
W = 1080
def font(n): return ImageFont.load_default(size=n)
def crop(name): return Image.open("in/" + name).convert("RGB").crop((0, 0, W, 3150))
def compose(out, title, panels):
    gap, head = 40, 230
    im = Image.new("RGB", (len(panels) * W + (len(panels) - 1) * gap, head + 3150), "white")
    d = ImageDraw.Draw(im)
    d.text((30, 25), title, fill="black", font=font(56))
    for i, (label, src, marks) in enumerate(panels):
        x = i * (W + gap)
        d.text((x + 30, 135), label, fill="black", font=font(44))
        im.paste(crop(src), (x, head))
        for top, bottom in marks:
            d.rectangle((x + 12, head + top, x + W - 12, head + bottom), outline=(255, 176, 0), width=8)
    im.resize((im.width // 2, im.height // 2), Image.LANCZOS).save("out/" + out, optimize=True)

compose("pair-1-grouping.png", "Threads > Recent: manual layout (main) vs Group by Project (PR). Synthetic data.", [
    ("Before: main bb3310fa", "before-10-running-detailed-expanded.png", [(850, 1030), (1130, 1230)]),
    ("After: PR 480d29ba, grouping on", "after-10-running-detailed-expanded.png", [(850, 1210)]),
])
compose("pair-2-waiting-collapsed.png", "Parents collapsed while a child awaits a background command. Synthetic data.", [
    ("Before: main bb3310fa", "before-10-running-detailed-collapsed.png", [(1645, 1760)]),
    ("After: PR 480d29ba, grouping on", "after-10-running-detailed-collapsed.png", [(1500, 1640)]),
])
compose("pair-3-wait-cleared.png", "PR 480d29ba: background wait present vs cleared (two synthetic scenes).", [
    ("Waiting", "after-10-running-detailed-collapsed.png", [(1500, 1640)]),
    ("Cleared", "after-30-stopped-detailed-collapsed.png", [(1500, 1640)]),
])
