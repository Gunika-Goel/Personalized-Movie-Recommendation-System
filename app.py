from flask import Flask, render_template, request, redirect, session
import sqlite3
from src.recommender import recommend_movies, get_popular_movies, movies

app = Flask(__name__)
app.secret_key = "secret123"


# ---------- HOME ----------
@app.route("/")
def home():
    return redirect("/login")


# ---------- SEARCH PAGE ----------
@app.route("/search")
def search():
    if "user_id" not in session:
        return redirect("/login")

    movie_list = movies["title"].tolist()
    return render_template("index.html", movie_list=movie_list)


# ---------- REGISTER ----------
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect("users.db")
        c = conn.cursor()
        c.execute(
            "INSERT INTO users (username, password) VALUES (?, ?)",
            (username, password)
        )
        conn.commit()
        conn.close()

        return redirect("/login")

    return render_template("register.html")


# ---------- LOGIN ----------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect("users.db")
        c = conn.cursor()
        user = c.execute(
            "SELECT * FROM users WHERE username=? AND password=?",
            (username, password)
        ).fetchone()
        conn.close()

        if user:
            session["user_id"] = user[0]
            return redirect("/dashboard")
        else:
            return "Invalid credentials"

    return render_template("login.html")


# ---------- DASHBOARD ----------
@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect("/login")

    user_id = session["user_id"]

    conn = sqlite3.connect("users.db")
    c = conn.cursor()
    pref = c.execute(
        "SELECT last_movie, genre, min_rating FROM user_preferences WHERE user_id=?",
        (user_id,)
    ).fetchone()
    conn.close()

    if pref:
        movie, genre, rating = pref
        recs = recommend_movies(movie, genre, rating)
    else:
        recs = get_popular_movies(5)

    return render_template("dashboard.html", movies=recs)


# ---------- RECOMMEND ----------
@app.route("/recommend", methods=["POST"])
def recommend():
    if "user_id" not in session:
        return redirect("/login")

    movie = request.form["movie"]
    genre = request.form["genre"]
    rating = float(request.form["rating"])
    user_id = session["user_id"]

    # save user preferences
    conn = sqlite3.connect("users.db")
    c = conn.cursor()
    c.execute("""
        INSERT OR REPLACE INTO user_preferences
        (user_id, last_movie, genre, min_rating)
        VALUES (?, ?, ?, ?)
    """, (user_id, movie, genre, rating))
    conn.commit()
    conn.close()

    recs = recommend_movies(movie, genre, rating)
    return render_template("results.html", movies=recs)


# ---------- LOGOUT ----------
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")


if __name__ == "__main__":
    app.run(debug=True)
