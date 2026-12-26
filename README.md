# 🎬 CineMatch – Movie Recommendation System

**Discover your next favourite movie with CineMatch!**

CineMatch is a content-based movie recommendation web application built using Python and Streamlit. It recommends movies similar to the user's selected movie using precomputed similarity scores and provides movie posters through The Movie Database (TMDB) API.

## ✨ Features

- 🎥 **Movie Recommendations:** Get recommendations based on your selected movie.
- 🖼️ **Movie Posters:** View movie posters using TMDB.
- 🎨 **Modern UI:** Enjoy a clean, dark, cinematic interface.
- ⚡ **Fast Recommendations:** Uses precomputed similarity scores.
- 🔢 **Adjustable Results:** Choose how many movie recommendations to display.

## 🛠️ Tech Stack

- **Language:** Python
- **Frontend:** Streamlit
- **Data Processing:** Pandas, NumPy
- **Machine Learning:** Scikit-learn
- **API Integration:** TMDB API
- **Model Storage:** Pickle

## 📁 Project Structure

```text
CineMatch/
│
├── app.py
├── Movie_recommendation_system.ipynb
├── requirements.txt
├── Dockerfile
├── .gitignore
├── README.md
│
├── movies.pkl          # Required movie data
└── similarity.pkl      # Required similarity matrix
```

> **Note:** The `.pkl` model files are not included in this repository. You must provide the required files before running the application.

## 🚀 Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/gauravshinde51/CineMatch.git
cd CineMatch
```

### 2. Create and activate a virtual environment

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

**Windows**

```bash
python -m venv .venv
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Add the required model files

Place `movies.pkl` and `similarity.pkl` in the project root directory.

### 5. Configure TMDB API key

Set your TMDB API key as an environment variable.

**macOS / Linux**

```bash
export TMDB_API_KEY="your_tmdb_api_key"
```

**Windows PowerShell**

```powershell
$env:TMDB_API_KEY="your_tmdb_api_key"
```

Get your API key from [TMDB](https://www.themoviedb.org/).

### 6. Run the application

```bash
streamlit run app.py
```

Open the local URL displayed in your terminal to explore CineMatch.

## 🧠 How It Works

1. Movie information is loaded from the preprocessed dataset.
2. Precomputed similarity scores are used to identify movies similar to the selected title.
3. The application retrieves the top recommendations.
4. Movie posters are fetched through the TMDB API.
5. Recommendations are displayed in an interactive Streamlit interface.

## 🔮 Future Improvements

- Deploy CineMatch as a public web application.
- Add genre-based filtering.
- Improve recommendation quality with additional movie metadata.
- Add user ratings and personalized recommendations.
- Integrate more movie information from TMDB.

## 👨‍💻 Author

**Gaurav Shinde**

- GitHub: [@gauravshinde51](https://github.com/gauravshinde51)
- Project: [CineMatch](https://github.com/gauravshinde51/CineMatch)

---

⭐ If you like this project, consider giving the repository a star!
