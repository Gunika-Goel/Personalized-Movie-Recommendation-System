from src.data_preprocessing import load_data, create_user_item_matrix
from src.similarity_model import compute_similarity
import re

# Load data
ratings, movies = load_data()

# Create matrix
matrix = create_user_item_matrix(ratings)

# Compute similarity
similarity_df = compute_similarity(matrix)

def clean_text(text):
    return re.sub(r'[^a-zA-Z ]', '', text).lower()

def movie_has_genre(movie_id, selected_genre):
    if selected_genre == "Any":
        return True

    genres = movies[movies["movieId"] == movie_id]["genres"].values[0]
    return selected_genre.lower() in genres.lower()


def recommend_movies(movie_name, selected_genre="Any", top_n=5):
    movie_name = movie_name.strip().lower()

    user_input = clean_text(movie_name)

    movies["clean_title"] = movies["title"].apply(clean_text)

    movie_row = movies[movies["clean_title"].str.contains(user_input, na=False)]


    if movie_row.empty:
        return []

    movie_id = movie_row.iloc[0]["movieId"]

    if movie_id not in similarity_df.columns:
        return []

    similar_scores = similarity_df[movie_id].sort_values(ascending=False)

    recommendations = []
    for mid in similar_scores.index[1:]:
        if movie_has_genre(mid, selected_genre):
            title = movies[movies["movieId"] == mid]["title"].values[0]
            recommendations.append(title)

        if len(recommendations) == top_n:
            break

    return recommendations
