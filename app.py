import os
import requests
from flask import Flask, render_template, request, redirect, url_for, flash, abort
from dotenv import load_dotenv
from models import db, Movie
from data_manager import DataManager

load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'fallback-secret-key')

# Configure SQLite database inside the project directory
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{os.path.join(basedir, 'moviweb.db')}"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)
data_manager = DataManager()

OMDB_API_KEY = os.getenv('OMDB_API_KEY')


def fetch_movie_from_omdb(title):
    """Fetch movie details from OMDb API by title."""
    if not OMDB_API_KEY:
        return None

    try:
        response = requests.get(
            "http://www.omdbapi.com/",
            params={"t": title, "apikey": OMDB_API_KEY},
            timeout=5
        )
        response.raise_for_status()
        data = response.json()

        if data.get("Response") == "True":
            year_str = data.get("Year", "")[:4]
            year = int(year_str) if year_str.isdigit() else None
            poster = data.get("Poster")
            if poster == "N/A":
                poster = None

            return {
                "name": data.get("Title", title),
                "director": data.get("Director", "Unknown"),
                "year": year,
                "poster_url": poster
            }
    except (requests.RequestException, ValueError) as e:
        print(f"OMDb API error: {e}")

    return None


# --- Routes ---

@app.route('/')
def index():
    users = data_manager.get_users()
    return render_template('index.html', users=users)


@app.route('/users', methods=['POST'])
def create_user():
    name = request.form.get('name', '').strip()
    if not name:
        flash("User name cannot be empty.", "error")
        return redirect(url_for('index'))

    data_manager.create_user(name)
    flash(f"User '{name}' created!", "success")
    return redirect(url_for('index'))


@app.route('/users/<int:user_id>/movies', methods=['GET'])
def get_movies(user_id):
    user = data_manager.get_user_by_id(user_id)
    if not user:
        abort(404)

    movies = data_manager.get_movies(user_id)
    return render_template('movies.html', user=user, movies=movies)


@app.route('/users/<int:user_id>/movies', methods=['POST'])
def add_movie(user_id):
    user = data_manager.get_user_by_id(user_id)
    if not user:
        abort(404)

    title = request.form.get('title', '').strip()
    if not title:
        flash("Please enter a movie title.", "error")
        return redirect(url_for('get_movies', user_id=user_id))

    omdb_data = fetch_movie_from_omdb(title)

    if omdb_data:
        new_movie = Movie(
            name=omdb_data['name'],
            director=omdb_data['director'],
            year=omdb_data['year'],
            poster_url=omdb_data['poster_url'],
            user_id=user_id
        )
    else:
        # Fallback if OMDb fails or movie isn't found
        new_movie = Movie(
            name=title,
            director="Unknown",
            year=None,
            poster_url=None,
            user_id=user_id
        )
        flash(f"Added '{title}', though full details were not found on OMDb.", "warning")

    data_manager.add_movie(new_movie)
    return redirect(url_for('get_movies', user_id=user_id))


@app.route('/users/<int:user_id>/movies/<int:movie_id>/update', methods=['POST'])
def update_movie(user_id, movie_id):
    new_title = request.form.get('new_title', '').strip()
    if not new_title:
        flash("Movie title cannot be empty.", "error")
        return redirect(url_for('get_movies', user_id=user_id))

    updated = data_manager.update_movie(movie_id, new_title)
    if not updated:
        abort(404)

    flash("Movie updated!", "success")
    return redirect(url_for('get_movies', user_id=user_id))


@app.route('/users/<int:user_id>/movies/<int:movie_id>/delete', methods=['POST'])
def delete_movie(user_id, movie_id):
    deleted = data_manager.delete_movie(movie_id)
    if not deleted:
        abort(404)

    flash("Movie removed from favorites.", "success")
    return redirect(url_for('get_movies', user_id=user_id))


# --- Error Handlers ---

@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404


@app.errorhandler(500)
def internal_server_error(e):
    return render_template('500.html'), 500


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)