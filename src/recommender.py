from src.data_preprocessing import load_data, create_user_item_matrix
from src.similarity_model import compute_similarity
import re

# Load data
ratings, movies = load_data()

# Popularity based on number of ratings
movie_popularity = ratings.groupby("movieId").size().sort_values(ascending=False)

# Average rating per movie
avg_ratings = ratings.groupby("movieId")["rating"].mean()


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

def movie_meets_rating(movie_id, min_rating):
    if min_rating == 0:
        return True

    if movie_id not in avg_ratings:
        return False

    return avg_ratings[movie_id] >= min_rating

def get_popular_movies(top_n=5):
    popular_ids = movie_popularity.head(top_n).index
    return movies[movies["movieId"].isin(popular_ids)]["title"].tolist()



def recommend_movies(movie_name, selected_genre="Any", min_rating=0, top_n=5):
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
        if( movie_has_genre(mid, selected_genre) and movie_meets_rating(mid,min_rating)):
            title = movies[movies["movieId"] == mid]["title"].values[0]
            recommendations.append(title)

        if len(recommendations) == top_n:
            break

    # Cold start fallback
    if not recommendations:
        return get_popular_movies(top_n)

    # If recommendations are less than required, fill with popular movies
    if len(recommendations) < top_n:
        popular = get_popular_movies(top_n)
        for movie in popular:
            if movie not in recommendations:
                recommendations.append(movie)
            if len(recommendations) == top_n:
                break

    return recommendations

