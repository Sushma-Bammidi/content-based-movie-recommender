import streamlit as st
import pickle
import pandas as pd
import requests

# -----------------------------
# Load data
# -----------------------------
movies_dict = pickle.load(open('movies.pkl', 'rb'))
movies = pd.DataFrame(movies_dict)

similarity = pickle.load(open('similarity.pkl', 'rb'))

OMDB_API_KEY = "2df54058"

# -----------------------------
# Functions
# -----------------------------
def fetch_poster(movie_title):
    url = f"http://www.omdbapi.com/?t={movie_title}&apikey={OMDB_API_KEY}"
    try:
        response = requests.get(url, timeout=5).json()
        poster = response.get("Poster")

        if poster and poster != "N/A":
            return poster
    except requests.exceptions.RequestException as e:
        print("OMDb error:", e)

    return "https://via.placeholder.com/500x750?text=No+Poster"


def recommend(movie):
    movie_index = movies[movies['title'] == movie].index[0]
    distances = similarity[movie_index]

    movies_list = sorted(
        list(enumerate(distances)),
        reverse=True,
        key=lambda x: x[1]
    )[1:6]

    recommended_names = []
    recommended_posters = []

    for i in movies_list:
        title = movies.iloc[i[0]].title
        recommended_names.append(title)
        recommended_posters.append(fetch_poster(title))

    return recommended_names, recommended_posters

# -----------------------------
# UI
# -----------------------------
st.title("🎬 Movie Recommendation System")

selected_movie_name = st.selectbox(
    "Select a movie",
    movies['title'].values
)

if st.button("Recommend"):
    names, posters = recommend(selected_movie_name)

    cols = st.columns(5)
    for idx, col in enumerate(cols):
        with col:
            st.text(names[idx])
            st.image(posters[idx])
