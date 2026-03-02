# default_template.py

from PIL import Image, ImageDraw, ImageFont


def draw_wrapped_text(draw, text, font, x, y, max_width, fill, line_spacing=10):
    words = text.split()
    lines = []
    current_line = ""

    for word in words:
        test_line = current_line + word + " "
        bbox = draw.textbbox((0, 0), test_line, font=font)
        if bbox[2] <= max_width:
            current_line = test_line
        else:
            lines.append(current_line)
            current_line = word + " "

    if current_line:
        lines.append(current_line)

    for line in lines:
        draw.text((x, y), line.strip(), font=font, fill=fill)
        y += font.size + line_spacing

    return y


def render_slide(
    bg_path,
    logo_path,
    output_path,
    data,
    fonts,
    slide_index,
    total_slides
):
    # ---------- Canvas ----------
    img = Image.open(bg_path).convert("RGBA")
    width, height = img.size
    draw = ImageDraw.Draw(img)

    # ---------- Safe Areas (NOW height exists) ----------
    TOP_SAFE_Y = 180
    BOTTOM_SAFE_Y = height - 160

    # ---------- Fonts ----------
    title_font = ImageFont.truetype(fonts["bold"], 75)
    subtitle_font = ImageFont.truetype(fonts["bold"], 48)
    body_font = ImageFont.truetype(fonts["bold"], 38)
    small_font = ImageFont.truetype(fonts["regular"], 32)
    footer_font = ImageFont.truetype(fonts["regular"], 28)
    header_font = ImageFont.truetype(fonts["regular"], 26)

    # ---------- Colors ----------
    WHITE = (255, 255, 255)
    ACCENT = (0, 200, 255)

    # ---------- Header ----------
    logo = Image.open(logo_path).convert("RGBA").resize((70, 70))
    img.paste(logo, (40, 40), logo)
    draw.text((125, 53), "AIUNDERHOOD", font=header_font, fill=WHITE)

    # Page number (top-center)
    page_text = f"{slide_index}/{total_slides}"
    bbox = draw.textbbox((0, 0), page_text, font=header_font)
    page_x = (width - (bbox[2] - bbox[0])) // 2
    draw.text((page_x, 40), page_text, font=header_font, fill=(160, 160, 160))

    # Arrow (top-right)
    if slide_index < total_slides:
        ax = width - 90
        ay = 50
        draw.polygon(
            [(ax, ay), (ax + 50, ay + 25), (ax, ay + 50)],
            fill=WHITE
        )

    # ---------- Vertical Flow ----------
    current_y = TOP_SAFE_Y

    # ---------- Title ----------
    current_y = draw_wrapped_text(
        draw,
        data["title"],
        title_font,
        40,
        current_y,
        width - 80,
        WHITE,
        line_spacing=12
    )

    # ---------- Subtitle ----------
    current_y += 8
    current_y = draw_wrapped_text(
        draw,
        f"({data['subtitle']})",
        subtitle_font,
        40,
        current_y,
        width - 80,
        ACCENT,
        line_spacing=10
    )

    current_y += 30  # breathing room

    # ---------- Content ----------
    for block in data["content"]:
        if current_y > BOTTOM_SAFE_Y:
            break

        current_y = draw_wrapped_text(
            draw,
            f"{block['key']}:",
            body_font,
            40,
            current_y,
            width - 80,
            ACCENT,
            line_spacing=6
        )

        if current_y > BOTTOM_SAFE_Y:
            break

        current_y = draw_wrapped_text(
            draw,
            block["value"],
            small_font,
            75,
            current_y,
            width - 120,
            WHITE,
            line_spacing=10
        )

        current_y += 20

    # ---------- Footer ----------
    footer_y = height - 75

    if slide_index < total_slides:
        footer_text = f"Next: {data['next']}"
        bbox = draw.textbbox((0, 0), footer_text, font=footer_font)
        draw.text(
            (width - (bbox[2] - bbox[0]) - 40, footer_y),
            footer_text,
            font=footer_font,
            fill=WHITE
        )

    # ---------- CTA (last slide only) ----------
    if slide_index == total_slides:
        draw.text(
            (100, height - 90),
            "→ Follow for more AI breakdowns",
            font=footer_font,
            fill=ACCENT
        )

    # ---------- Save ----------
    img.save(output_path)
