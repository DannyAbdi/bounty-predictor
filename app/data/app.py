import os
import requests
import streamlit as st
import pandas as pd

from pathlib import Path
from io import BytesIO
from urllib.parse import urlparse

from PIL import Image, ImageOps
from poster import generate_poster


# --------------------------------------------------
# Page configuration
# --------------------------------------------------

st.set_page_config(
    page_title="One Piece Bounty Predictor",
    page_icon="🏴‍☠️",
    layout="centered",
    initial_sidebar_state="collapsed"
)


# --------------------------------------------------
# Project paths
# --------------------------------------------------

APP_DIR = Path(__file__).resolve().parent

LOCAL_PREVIEW = (
    os.getenv("BOUNTY_LOCAL_PREVIEW") == "1"
)

DATA_PATH = APP_DIR / "data" / (
    "characters.csv"
    if LOCAL_PREVIEW
    else "characters_public.csv"
)


# --------------------------------------------------
# Page styling
# --------------------------------------------------

st.markdown(
    """
    <style>

    .block-container {
        max-width: 760px;
        padding-top: 2rem;
        padding-bottom: 2rem;
    }

    .main-title {
        text-align: center;
        font-size: 52px;
        font-family: Georgia, serif;
        font-weight: bold;
        margin-bottom: 0;
    }

    .subtitle {
        text-align: center;
        font-family: Georgia, serif;
        font-size: 25px;
        margin-bottom: 30px;
    }

    .bounty-label {
        text-align: center;
        font-size: 15px;
        opacity: 0.7;
    }

    .bounty-value {
        text-align: center;
        font-size: clamp(18px, 4vw, 27px);
        font-weight: bold;
        font-family: Georgia, serif;
        overflow-wrap: anywhere;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# --------------------------------------------------
# Load character dataset
# --------------------------------------------------

@st.cache_data
def load_characters(path, modified_time):

    df = pd.read_csv(
        path,
        dtype={
            "character": str,
            "predicted_bounty": "Int64",
            "known_bounty": "Int64",
            "image_url": "string"
        }
    )

    df["image_url"] = df["image_url"].fillna("")

    return df.sort_values(
        "character"
    ).reset_index(drop=True)


if not DATA_PATH.exists():

    st.error(
        f"Character dataset not found: {DATA_PATH.name}"
    )

    st.stop()


characters_df = load_characters(
    DATA_PATH,
    DATA_PATH.stat().st_mtime
)


# --------------------------------------------------
# Download character portraits
# --------------------------------------------------

ALLOWED_IMAGE_HOSTS = {
    "hlryizauzapedkefdviw.supabase.co"
}


@st.cache_data(
    ttl=3600,
    max_entries=64,
    show_spinner=False
)
def load_portrait(image_url):

    if not image_url:
        return None

    parsed_url = urlparse(image_url)

    if (
        parsed_url.scheme != "https"
        or parsed_url.netloc not in ALLOWED_IMAGE_HOSTS
    ):
        return None

    try:

        with requests.get(
            image_url,
            timeout=(5, 10),
            stream=True,
            allow_redirects=False
        ) as response:

            response.raise_for_status()

            if response.status_code != 200:
                return None

            content = BytesIO()

            for chunk in response.iter_content(
                chunk_size=65536
            ):

                content.write(chunk)

                # Maximum image size: 8 MB
                if content.tell() > 8 * 1024 * 1024:
                    return None

        content.seek(0)

        with Image.open(content) as image:

            if image.width * image.height > 20_000_000:
                return None

            image = ImageOps.exif_transpose(image)

            return image.convert("RGB")

    except (
        requests.RequestException,
        OSError,
        ValueError,
        Image.DecompressionBombError
    ):

        return None


# --------------------------------------------------
# Format bounty values
# --------------------------------------------------

def format_bounty(value):

    if pd.isna(value):
        return "Unknown"

    return f"B {int(value):,}"


# --------------------------------------------------
# Application title
# --------------------------------------------------

st.markdown(
    """
    <div class="main-title">ONE PIECE</div>
    <div class="subtitle">Bounty Predictor</div>
    """,
    unsafe_allow_html=True
)


# --------------------------------------------------
# Character search
# --------------------------------------------------

character_names = characters_df[
    "character"
].tolist()

if not character_names:

    st.error("The character dataset is empty.")

    st.stop()

default_character = "Monkey D. Luffy"

default_index = (
    character_names.index(default_character)
    if default_character in character_names
    else 0
)

selected_character = st.selectbox(
    "Search for a character",
    options=character_names,
    index=default_index,
    placeholder="Enter a character name..."
)


# --------------------------------------------------
# Retrieve selected character data
# --------------------------------------------------

character = characters_df.loc[
    characters_df["character"] == selected_character
].iloc[0]

predicted_bounty = int(
    character["predicted_bounty"]
)

known_bounty = character["known_bounty"]

bounty_status = character["bounty_status"]

image_url = character["image_url"]


# Restrict publicly displayed portraits
if not LOCAL_PREVIEW:

    approved = str(
        character.get(
            "image_publication_approved",
            False
        )
    ).lower() == "true"

    if not approved:
        image_url = ""


# --------------------------------------------------
# Generate wanted poster
# --------------------------------------------------

with st.spinner("Generating wanted poster..."):

    portrait = load_portrait(image_url)

    if portrait is not None:

        st.write("Original image dimensions:", portrait.size)

        st.image(
            portrait,
            caption="Original image from API",
            width=300
        )

        st.write("Source URL:", image_url)

    poster = generate_poster(
        character_name=selected_character,
        predicted_bounty=predicted_bounty,
        portrait=portrait
    )


# --------------------------------------------------
# Display wanted poster
# --------------------------------------------------

left, centre, right = st.columns([1, 4, 1])

with centre:

    st.image(
        poster,
        width="stretch"
    )


# --------------------------------------------------
# Bounty comparison
# --------------------------------------------------

if bounty_status == "current":

    known_label = "Current bounty"

elif bounty_status == "last_known":

    known_label = "Last known bounty"

else:

    known_label = "Known bounty"


left, right = st.columns(2)

with left:

    st.markdown(
        f"""
        <div class="bounty-label">
            Predicted bounty
        </div>

        <div class="bounty-value">
            {format_bounty(predicted_bounty)}
        </div>
        """,
        unsafe_allow_html=True
    )

with right:

    st.markdown(
        f"""
        <div class="bounty-label">
            {known_label}
        </div>

        <div class="bounty-value">
            {format_bounty(known_bounty)}
        </div>
        """,
        unsafe_allow_html=True
    )


# --------------------------------------------------
# Footer
# --------------------------------------------------

st.divider()

st.caption(
    "Unofficial One Piece fan project. "
    "Bounty predictions are hypothetical machine "
    "learning estimates. Known bounty information "
    "may be outdated."
)

if portrait is not None:

    attribution = character.get(
        "image_attribution",
        "Portrait reference via One Piece API"
    )

    if pd.notna(attribution) and attribution:

        st.caption(str(attribution))