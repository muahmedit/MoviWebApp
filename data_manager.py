from sqlalchemy.exc import SQLAlchemyError
from models import db, User, Movie


class DataManager:
    def create_user(self, name):
        """Add a new user to the database."""
        try:
            new_user = User(name=name.strip())
            db.session.add(new_user)
            db.session.commit()
            return new_user
        except SQLAlchemyError as e:
            db.session.rollback()
            raise RuntimeError(f"Database error creating user: {e}")

    def get_users(self):
        """Return a list of all users."""
        try:
            return User.query.order_by(User.name).all()
        except SQLAlchemyError as e:
            raise RuntimeError(f"Database error fetching users: {e}")

    def get_user_by_id(self, user_id):
        """Return a single user or None."""
        return db.session.get(User, user_id)

    def get_movies(self, user_id):
        """Return a list of all movies for a specific user."""
        try:
            return Movie.query.filter_by(user_id=user_id).all()
        except SQLAlchemyError as e:
            raise RuntimeError(f"Database error fetching movies: {e}")

    def add_movie(self, movie):
        """Add a new Movie object to the database."""
        try:
            db.session.add(movie)
            db.session.commit()
            return movie
        except SQLAlchemyError as e:
            db.session.rollback()
            raise RuntimeError(f"Database error adding movie: {e}")

    def update_movie(self, movie_id, new_title):
        """Update the title of a specific movie."""
        try:
            movie = db.session.get(Movie, movie_id)
            if not movie:
                return None
            movie.name = new_title.strip()
            db.session.commit()
            return movie
        except SQLAlchemyError as e:
            db.session.rollback()
            raise RuntimeError(f"Database error updating movie: {e}")

    def delete_movie(self, movie_id):
        """Delete a movie from the database."""
        try:
            movie = db.session.get(Movie, movie_id)
            if not movie:
                return False
            db.session.delete(movie)
            db.session.commit()
            return True
        except SQLAlchemyError as e:
            db.session.rollback()
            raise RuntimeError(f"Database error deleting movie: {e}")