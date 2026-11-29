from PIL import Image, ImageDraw, ImageFont, ImageOps

WIDTH = 700
HEIGHT = 1000
INK = '#422C19'
FONT_CANDIDATES = [
    'georgiab.ttf',
    'timesbd.ttf',
    'DejaVuSerif-Bold.ttf',
    '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf',
]


def get_font(size):
    for font_name in FONT_CANDIDATES:
        try:
            return ImageFont.truetype(font_name, size)
        except OSError:
            continue
    return ImageFont.load_default(size=size)


def draw_centered_text(draw, text, y, font_size, max_width=600, colour=INK):
    font_size = max(10, font_size)
    font = get_font(font_size)
    while font_size > 10:
        bbox = draw.textbbox((0, 0), text, font=font)
        if bbox[2] - bbox[0] <= max_width:
            break
        font_size = max(10, font_size - 2)
        font = get_font(font_size)
    draw.text((WIDTH // 2, y), text, font=font, fill=colour, anchor='mm')


def create_background():
    noise = Image.effect_noise((WIDTH, HEIGHT), 12)
    background = ImageOps.colorize(noise, black='#B79560', white='#F9EAC8')
    draw = ImageDraw.Draw(background)
    draw.rectangle((20, 20, WIDTH - 20, HEIGHT - 20), outline='#88683D', width=3)
    draw.rectangle((30, 30, WIDTH - 30, HEIGHT - 30), outline='#A88754', width=1)
    return background


def create_placeholder(width, height):
    image = Image.new('RGB', (width, height), '#AD9878')
    draw = ImageDraw.Draw(image)
    centre_x = width // 2
    draw.ellipse((centre_x - 75, 65, centre_x + 75, 215), fill='#5D5040')
    draw.ellipse((centre_x - 180, 210, centre_x + 180, height + 120), fill='#5D5040')
    return image


def prepare_portrait(portrait, width, height):
    portrait = ImageOps.exif_transpose(portrait).convert('RGB')
    original_width, original_height = portrait.size
    if original_width * height <= original_height * width:
        crop_height = max(1, round(original_width * height / width))
        box = (0, 0, original_width, crop_height)
    else:
        crop_width = max(1, round(original_height * width / height))
        left = (original_width - crop_width) // 2
        box = (left, 0, left + crop_width, original_height)
    print(f'FACE CROP V3 | source={portrait.size} | crop={box}', flush=True)
    return portrait.crop(box).resize((width, height), Image.Resampling.LANCZOS)


def generate_poster(character_name, predicted_bounty, portrait=None):
    poster = create_background()
    draw = ImageDraw.Draw(poster)
    draw_centered_text(draw, 'WANTED', y=105, font_size=120)
    photo_width, photo_height = 590, 440
    photo_x, photo_y = (WIDTH - photo_width) // 2, 185
    if portrait is None:
        photo = create_placeholder(photo_width, photo_height)
    else:
        photo = prepare_portrait(portrait, photo_width, photo_height)
    poster.paste(photo, (photo_x, photo_y))
    draw.rectangle((photo_x - 3, photo_y - 3, photo_x + photo_width + 3, photo_y + photo_height + 3), outline=INK, width=4)
    draw_centered_text(draw, 'DEAD OR ALIVE', y=665, font_size=55)
    draw_centered_text(draw, character_name.upper(), y=740, font_size=65)
    draw_centered_text(draw, f'B {int(predicted_bounty):,}', y=825, font_size=72)
    draw_centered_text(draw, 'PREDICTED BOUNTY', y=880, font_size=23)
    draw_centered_text(draw, 'MARINE', y=935, font_size=46)
    return poster
