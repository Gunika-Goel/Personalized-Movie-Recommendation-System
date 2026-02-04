from flask import Flask, render_template, request
from src.recommender import recommend_movies, movies
import json

app = Flask(__name__)

@app.route("/")
def home():
    movie_list = movies["title"].tolist()
    return render_template("index.html", movie_list=movie_list)

@app.route("/recommend", methods=["POST"])
def recommend():
    movie_name = request.form["movie"]
    selected_genre = request.form["genre"]
    min_rating=float(request.form["rating"])
    recommended_movies = recommend_movies(
        movie_name,
        selected_genre,min_rating
    )

    return render_template("results.html", movies=recommended_movies)


if __name__ == "__main__":
    app.run(debug=True)


