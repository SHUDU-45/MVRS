import streamlit as st
import pickle
import pandas as pd
import requests
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def fetch_movie_details(movie_id):
    response = requests.get(
        'https://api.themoviedb.org/3/movie/{}?api_key=70b53d0b368183a90a29e7ed7f3caf5f&language=en-US'.format(movie_id)
    )
    data = response.json()
    poster = "https://image.tmdb.org/t/p/w500/" + data['poster_path']
    rating = round(data['vote_average'], 1)
    return poster, rating

def recommend(movie):
    movie_index = movies[movies['title'] == movie].index[0]
    distances = similarity[movie_index]
    movies_list = sorted(list(enumerate(distances)), reverse=True, key=lambda x: x[1])[1:6]
    recommended_movies = []
    recommended_movies_poster = []
    recommended_movies_rating = []
    for i in movies_list:
        movie_id = movies.iloc[i[0]].movie_id
        poster, rating = fetch_movie_details(movie_id)
        recommended_movies.append(movies.iloc[i[0]].title)
        recommended_movies_poster.append(poster)
        recommended_movies_rating.append(rating)
    return recommended_movies, recommended_movies_poster, recommended_movies_rating

# ✅ Fixed: use absolute paths so it works on Streamlit Cloud too
movies_dict = pickle.load(open(os.path.join(BASE_DIR, 'movie_dict.pkl'), 'rb'))
movies = pd.DataFrame(movies_dict)
similarity = pickle.load(open(os.path.join(BASE_DIR, 'similarity.pkl'), 'rb'))

st.title('🎬  CineMatch – Smart Movie Finder')

st.sidebar.title("About This Website")
st.sidebar.write("""
CineMatch is a content-based movie recommendation system that suggests films similar to a user's selected movie.

When a movie is chosen, the system:
- Analyzes its content (overview, genres, keywords, etc.)
- Compares it with other movies using similarity scoring
- Recommends the top 5 most relevant matches

The system focuses on content similarity, providing personalized and meaningful recommendations rather than popularity-based suggestions.

Enjoy discovering your next favorite movie!
""")

selected_movie_name = st.selectbox(
    "Discover Movies Tailored to Your Taste.",
    movies['title'].values
)

if st.button('Recommend'):
    names, posters, ratings = recommend(selected_movie_name)
    cols = st.columns(5)
    for i, col in enumerate(cols):
        with col:
            st.image(posters[i])
            st.markdown(f"**{names[i]}**")
            st.markdown(f"⭐ {ratings[i]} / 10")