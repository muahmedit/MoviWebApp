from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class User(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(100), nullable=False)
    movies = db.relationship('Movie', backref='user', cascade='all, delete-orphan', lazy=True)

    def __repr__(self):
        return f"<User {self.id}: {self.name}>"


class Movie(db.Model):
    __tablename__ = 'movies'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(200), nullable=False)
    director = db.Column(db.String(150), nullable=True)
    year = db.Column(db.Integer, nullable=True)
    poster_url = db.Column(db.String(500), nullable=True)

    # Foreign key linking each movie to a user
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    def __repr__(self):
        return f"<Movie {self.id}: {self.name} ({self.year})>"