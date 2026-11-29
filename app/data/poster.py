from PIL import Image, ImageDraw, ImageFont, ImageOps


WIDTH = 700
HEIGHT = 1000

INK = "#422C19"

FONT_CANDIDATES = [
    "georgiab.ttf",
    "timesbd.ttf",
    "DejaVuSerif-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
]


def get_font(size):

    for font_name in FONT_CANDIDATES:

        try:
            return ImageFont.truetype(font_name, size)

        except OSError:
            continue

    return ImageFont.load_default(size=size)


def draw_centered_text(
    draw,
    text,
    y,
    font_size,
    max_width=600,
    colour=INK
):

    while font_size > 10:

        font = get_font(font_size)

        bbox = draw.textbbox(
            (0, 0),
            text,
            font=font
        )

        text_width = bbox[2] - bbox[0]

        if text_width <= max_width:
            break

        font_size -= 2

    draw.text(
        (WIDTH // 2, y),
        text,
        font=font,
        fill=colour,
        anchor="mm"
    )


def create_background():

    noise = Image.effect_noise(
        (WIDTH, HEIGHT),
        12
    )

    background = ImageOps.colorize(
        noise,
        black="#B79560",
        white="#F9EAC8"
    )

    draw = ImageDraw.Draw(background)

    draw.rectangle(
        (20, 20, WIDTH - 20, HEIGHT - 20),
        outline="#88683D",
        width=3
    )

    draw.rectangle(
        (30, 30, WIDTH - 30, HEIGHT - 30),
        outline="#A88754",
        width=1
    )

    return background


def create_placeholder(width, height):

    image = Image.new(
        "RGB",
        (width, height),
        "#AD9878"
    )

    draw = ImageDraw.Draw(image)

    centre_x = width // 2

    # Head
    draw.ellipse(
        (
            centre_x - 75,
            65,
            centre_x + 75,
            215
        ),
        fill="#5D5040"
    )

    # Body
    draw.ellipse(
        (
            centre_x - 180,
            210,
            centre_x + 180,
            height + 120
        ),
        fill="#5D5040"
    )

    return image


def prepare_portrait(portrait, width, height):

    portrait = portrait.convert("RGB")

    original_width, original_height = portrait.size

    target_ratio = width / height
    original_ratio = original_width / original_height

    if original_ratio < target_ratio:

        # Tall image: crop from the top
        crop_height = max(
            1,
            round(original_width / target_ratio)
        )

        crop_box = (
            0,
            0,
            original_width,
            crop_height
        )

    else:

        # Wide image: crop horizontally from the centre
        crop_width = max(
            1,
            round(original_height * target_ratio)
        )

        left = (original_width - crop_width) // 2

        crop_box = (
            left,
            0,
            left + crop_width,
            original_height
        )

    cropped = portrait.crop(crop_box)

    print("NEW PORTRAIT CROPPING CODE EXECUTED")
    print("Original dimensions:", portrait.size)
    print("Crop coordinates:", crop_box)

    return cropped.resize(
        (width, height),
        Image.Resampling.LANCZOS
    )


def generate_poster(
    character_name,
    predicted_bounty,
    portrait=None
):

    poster = create_background()

    draw = ImageDraw.Draw(poster)

    # WANTED heading
    draw_centered_text(
        draw,
        "WANTED",
        y=105,
        font_size=120
    )

    # Portrait dimensions
    photo_width = 590
    photo_height = 440

    photo_x = (WIDTH - photo_width) // 2
    photo_y = 185

    # Prepare character portrait
    if portrait is None:

        photo = create_placeholder(
            photo_width,
            photo_height
        )

    else:

        photo = prepare_portrait(
            portrait,
            photo_width,
            photo_height
        )

    # Paste portrait onto poster
    poster.paste(
        photo,
        (photo_x, photo_y)
    )

    # Portrait border
    draw.rectangle(
        (
            photo_x - 3,
            photo_y - 3,
            photo_x + photo_width + 3,
            photo_y + photo_height + 3
        ),
        outline=INK,
        width=4
    )

    # DEAD OR ALIVE
    draw_centered_text(
        draw,
        "DEAD OR ALIVE",
        y=665,
        font_size=55
    )

    # Character name
    draw_centered_text(
        draw,
        character_name.upper(),
        y=740,
        font_size=65
    )

    # Predicted bounty
    formatted_bounty = f"B {int(predicted_bounty):,}"

    draw_centered_text(
        draw,
        formatted_bounty,
        y=825,
        font_size=72
    )

    draw_centered_text(
        draw,
        "PREDICTED BOUNTY",
        y=880,
        font_size=23
    )

    # Marine heading
    draw_centered_text(
        draw,
        "MARINE",
        y=935,
        font_size=46
    )

    return poster