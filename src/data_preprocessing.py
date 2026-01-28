import pandas as pd

def load_data():
    ratings = pd.read_csv("data/ratings.csv")
    movies = pd.read_csv("data/movies.csv")
    return ratings, movies

def create_user_item_matrix(ratings):
    matrix = ratings.pivot_table(
        index='userId',
        columns='movieId',
        values='rating'
    )
    return matrix.fillna(0)
