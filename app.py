
import os
import pickle
import requests
import pandas as pd
import streamlit as st

# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="CineMatch | Movie Discovery",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =========================================================
# CONFIGURATION
# =========================================================

TMDB_API_KEY = os.getenv("TMDB_API_KEY", "").strip()

TMDB_IMAGE_BASE = "https://image.tmdb.org/t/p/w500"

PLACEHOLDER_POSTER = (
    "https://placehold.co/500x750/171717/ffffff?text=Poster+Unavailable"
)

# =========================================================
# CUSTOM CSS
# =========================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Playfair+Display:wght@600;700&display=swap');

.stApp {
    background: #0b0b0f;
    color: #f5f5f5;
    font-family: 'DM Sans', sans-serif;
}

header[data-testid="stHeader"] {
    background: transparent;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 4rem;
    max-width: 1500px;
}

[data-testid="stSidebar"] {
    background: #121218;
    border-right: 1px solid #25252e;
}

.hero {
    padding: 42px 38px;
    border: 1px solid #34303b;
    border-radius: 20px;
    background: linear-gradient(115deg, #21151d 0%, #15131b 50%, #101018 100%);
    margin-bottom: 32px;
}

.hero-tag {
    color: #ff647c;
    font-size: 12px;
    font-weight: 800;
    letter-spacing: 3px;
    text-transform: uppercase;
}

.hero h1 {
    font-family: 'Playfair Display', serif;
    font-size: clamp(35px, 5vw, 57px);
    color: #ffffff;
    margin: 15px 0 10px 0;
    line-height: 1.15;
}

.hero p {
    color: #b9b6c1;
    font-size: 16px;
    margin-bottom: 0;
}

.section-heading {
    font-size: 24px;
    font-weight: 800;
    color: #ffffff;
    margin: 22px 0 5px 0;
}

.section-subtitle {
    color: #96939f;
    font-size: 13px;
    margin-bottom: 22px;
}

.movie-card {
    background: #17171f;
    border: 1px solid #292933;
    border-radius: 13px;
    padding: 11px;
    margin-top: 8px;
    min-height: 75px;
    transition: all 0.2s ease;
}

.movie-card:hover {
    border-color: #e34c68;
    transform: translateY(-3px);
}

.movie-title {
    font-size: 14px;
    font-weight: 700;
    color: #ffffff;
    line-height: 1.4;
    margin-bottom: 4px;
}

.movie-meta {
    font-size: 11px;
    color: #aaa6b2;
}

.stButton > button {
    background: linear-gradient(90deg, #e74462, #bd294a);
    color: white;
    border: none;
    border-radius: 9px;
    padding: 12px 22px;
    font-weight: 700;
    min-height: 46px;
    transition: all 0.2s ease;
}

.stButton > button:hover {
    background: linear-gradient(90deg, #f35a75, #d53657);
    color: white;
    border: none;
    transform: translateY(-2px);
}

.stSelectbox label,
.stSlider label {
    color: #e5e2ea !important;
    font-weight: 600 !important;
}

div[data-baseweb="select"] > div {
    background: #191920;
    border-color: #34343e;
    border-radius: 9px;
}

div[data-testid="stImage"] img {
    border-radius: 11px;
    object-fit: cover;
}

hr {
    border-color: #292933;
}

.footer {
    text-align: center;
    color: #777480;
    font-size: 12px;
    padding-top: 30px;
}

</style>
""", unsafe_allow_html=True)


# =========================================================
# LOAD MOVIE DATA
# =========================================================

@st.cache_resource
def load_data():

    with open("movies.pkl", "rb") as file:
        movie_data = pickle.load(file)

    with open("similarity.pkl", "rb") as file:
        similarity_data = pickle.load(file)

    if not isinstance(movie_data, pd.DataFrame):
        movie_data = pd.DataFrame(movie_data)

    movie_data = movie_data.reset_index(drop=True)

    if "title" not in movie_data.columns:
        raise ValueError("Dataset does not contain a title column.")

    if len(movie_data) != len(similarity_data):
        raise ValueError("Movie dataset and similarity matrix sizes do not match.")

    return movie_data, similarity_data


try:
    movies, similarity = load_data()
    movies_list = movies["title"].dropna().tolist()

except Exception as error:
    st.error(f"Unable to load movie data: {error}")
    st.stop()


# =========================================================
# POSTER FETCHING
# =========================================================

@st.cache_data(ttl=86400)
def fetch_poster_from_id(movie_id, api_key):

    if not api_key or pd.isna(movie_id):
        return None

    try:
        url = f"https://api.themoviedb.org/3/movie/{int(movie_id)}"

        response = requests.get(
            url,
            params={
                "api_key": api_key,
                "language": "en-US"
            },
            timeout=10
        )

        if response.status_code != 200:
            return None

        poster_path = response.json().get("poster_path")

        if poster_path:
            return f"{TMDB_IMAGE_BASE}{poster_path}"

    except (ValueError, TypeError, requests.RequestException):
        return None

    return None


def get_poster(row):

    poster_url = None

    # First try poster path from the dataset
    if "poster_path" in row.index:

        poster_path = row.get("poster_path")

        if isinstance(poster_path, str) and poster_path.strip():
            if poster_path.startswith("http"):
                return poster_path

            if poster_path.lower() not in ("nan", "none"):
                return f"{TMDB_IMAGE_BASE}/{poster_path.lstrip('/')}"

    # Then try TMDB movie ID
    for column in ["movie_id", "id"]:

        if column in row.index:

            movie_id = row.get(column)

            if pd.notna(movie_id):
                poster_url = fetch_poster_from_id(
                    movie_id,
                    TMDB_API_KEY
                )

                if poster_url:
                    return poster_url

    return PLACEHOLDER_POSTER


# =========================================================
# RECOMMENDATION ENGINE
# =========================================================

def recommend(movie, top_k):

    matches = movies.index[movies["title"] == movie].tolist()

    if not matches:
        return []

    movie_position = matches[0]

    distances = list(
        enumerate(similarity[movie_position])
    )

    distances = sorted(
        distances,
        key=lambda item: item[1],
        reverse=True
    )

    results = []

    for movie_index, score in distances:

        if movie_index == movie_position:
            continue

        if movie_index < 0 or movie_index >= len(movies):
            continue

        row = movies.iloc[movie_index]

        results.append({
            "title": row["title"],
            "poster": get_poster(row),
            "score": float(score)
        })

        if len(results) >= top_k:
            break

    return results


# =========================================================
# SIDEBAR
# =========================================================

with st.sidebar:

    st.markdown("## 🎬 CineMatch")

    st.caption("YOUR PERSONAL MOVIE DISCOVERY ENGINE")

    st.markdown("---")

    st.markdown("### About the project")

    st.write(
        "Discover movies similar to your favourites "
        "using a content-based recommendation engine."
    )

    st.markdown("---")

    st.markdown("### Technology")

    st.markdown("""
    - Python
    - Streamlit
    - Pandas & NumPy
    - Scikit-learn
    - Cosine Similarity
    - TMDB API
    """)

    st.markdown("---")

    st.caption(f"Movies available: {len(movies_list):,}")

    if TMDB_API_KEY:
        st.success("TMDB API configured")
    else:
        st.warning("TMDB API key not configured")


# =========================================================
# HERO SECTION
# =========================================================

st.markdown("""
<div class="hero">
    <div class="hero-tag">DISCOVER • EXPLORE • WATCH</div>
    <h1>Find your next<br>favourite movie.</h1>
    <p>
        Tell us what you love. We'll find movies
        that match your taste.
    </p>
</div>
""", unsafe_allow_html=True)


# =========================================================
# MOVIE SELECTION
# =========================================================

st.markdown(
    '<div class="section-heading">Explore movies</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="section-subtitle">Choose a movie to discover similar titles.</div>',
    unsafe_allow_html=True
)

col1, col2 = st.columns([3, 1])

with col1:

    selected_movie = st.selectbox(
        "Choose your favourite movie",
        movies_list,
        index=0
    )

with col2:

    top_k = st.select_slider(
        "Recommendations",
        options=[5, 10, 15, 20],
        value=5
    )


st.markdown("")

recommend_button = st.button(
    "✦  Discover Movies",
    use_container_width=True
)


# =========================================================
# RECOMMENDATION RESULTS
# =========================================================

if recommend_button:

    with st.spinner("Finding movies you'll love..."):

        recommendations = recommend(
            selected_movie,
            top_k
        )

    if not recommendations:

        st.error("No recommendations found. Try another movie.")

    else:

        st.session_state["recommendations"] = recommendations
        st.session_state["selected_movie"] = selected_movie


if "recommendations" in st.session_state:

    results = st.session_state["recommendations"]

    st.markdown("---")

    st.markdown(
        f'<div class="section-heading">Because you watched '
        f'{st.session_state["selected_movie"]}</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-subtitle">'
        'Here are your recommended movies.'
        '</div>',
        unsafe_allow_html=True
    )

    cols_per_row = 5

    for row_start in range(0, len(results), cols_per_row):

        cols = st.columns(cols_per_row)

        for i, col in enumerate(cols):

            index = row_start + i

            if index >= len(results):
                break

            movie = results[index]

            with col:

                st.image(
                    movie["poster"],
                    use_container_width=True
                )

                st.markdown(
                    f'<div class="movie-card">'
                    f'<div class="movie-title">{movie["title"]}</div>'
                    f'<div class="movie-meta">'
                    f'Match score: {movie["score"]:.2%}'
                    f'</div></div>',
                    unsafe_allow_html=True
                )

                st.markdown("")


# =========================================================
# FOOTER
# =========================================================

st.markdown("---")

st.markdown("""
<div class="footer">
    CINE MATCH · MOVIE RECOMMENDATION SYSTEM<br>
    Built with Python & Streamlit
</div>
""", unsafe_allow_html=True)
