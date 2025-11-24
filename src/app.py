"""
This module takes care of starting the API Server, Loading the DB and Adding the endpoints
"""
import os
from flask import Flask, request, jsonify, url_for
from flask_migrate import Migrate
from flask_swagger import swagger
from flask_cors import CORS
from utils import APIException, generate_sitemap
from admin import setup_admin
from models import db, User, Characters, Planets, FavoritesPlanets, FavoritesCharacters
# from models import Person
# importamos los modelos


app = Flask(__name__)
app.url_map.strict_slashes = False

db_url = os.getenv("DATABASE_URL")
if db_url is not None:
    app.config['SQLALCHEMY_DATABASE_URI'] = db_url.replace(
        "postgres://", "postgresql://")
else:
    app.config['SQLALCHEMY_DATABASE_URI'] = "sqlite:////tmp/test.db"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

MIGRATE = Migrate(app, db)
db.init_app(app)
CORS(app)
setup_admin(app)

# Handle/serialize errors like a JSON object


@app.errorhandler(APIException)
def handle_invalid_usage(error):
    return jsonify(error.to_dict()), error.status_code

# generate sitemap with all your endpoints


@app.route('/')
def sitemap():
    return generate_sitemap(app)

# ENDPOINT GET USERS


@app.route('/users', methods=['GET'])
def handle_hello():
    users = User.query.all()
    if not users:
        return jsonify({"error": "No hay usuarios"}), 404
    #  usamos el metodo serialize para obtener todos los datos de los usuarios
    return jsonify([user.serialize() for user in users]), 200


# ENDPOINT GET CHARACTERS
@app.route('/people', methods=['GET'])
def get_all_people():
    peoples = Characters.query.all()
    if not peoples:
        return jsonify({"error": "No hay personajes"}), 404
    # usamos el metodo serialize para obtener todos los datos de los personajes
    return jsonify([person.serialize() for person in peoples]), 200

# ENDPOINT GET CHARACTER BY ID


@app.route('/people/<int:people_id>', methods=['GET'])
def get_people(people_id):
    character = Characters.query.get(people_id)
    if not character:
        return jsonify({"error": "Personaje no encontrado"}), 404
    return jsonify(character.serialize()), 200


# ENDPOINT GET PLANETS
@app.route('/planets', methods=['GET'])
def get_all_planet():
    planets = Planets.query.all()
    if not planets:
        return jsonify({"error": "No hay planetas"}), 404
    # usamos el metodo serialize
    return jsonify([planet.serialize() for planet in planets]), 200

# ENDPOINT GET PLANET BY ID


@app.route('/planets/<int:planet_id>', methods=['GET'])
def get_planet(planet_id):
    planet = Planets.query.get(planet_id)
    if not planet:
        return jsonify({"error": "Personaje no encontrado"}), 404
    return jsonify(planet.serialize()), 200

# ENDPOINT PLANET FAVORITE BY ID


@app.route('/users/<int:user_id>/favorite/planet/<int:planet_id>', methods=['POST'])
def add_favorite_planet(user_id, planet_id):
    user = User.query.get(user_id)
    if not user:
        return jsonify({"error": "Usuario no encontrado"}), 404

    planet = Planets.query.get(planet_id)
    if not planet:
        return jsonify({"error": "Planeta no encontrado"}), 404

    favorites = FavoritesPlanets(user_id=user_id, planet_id=planet.id)
    db.session.add(favorites)
    db.session.commit()

    return jsonify({"successful": "Planeta añadido a favoritos"}), 200

# ENDPOINT CHARACTER FAVORITE BY ID


@app.route('/users/<int:user_id>/favorite/character/<int:character_id>', methods=['POST'])
def add_favorite_character(user_id, character_id):

    user = User.query.get(user_id)
    if not user:
        return jsonify({"error": "Usuario no encontrado"}), 404

    character = Characters.query.get(character_id)
    if not character:
        return jsonify({"error": "Personaje no encontrado"}), 404

    favorites = FavoritesCharacters(user_id=user.id, character_id=character.id)
    db.session.add(favorites)
    db.session.commit()

    return jsonify({"successful": "Personaje añadido a favoritos"}), 200

# ENDPOINT GET FAVORITES


@app.route('/users/<int:user_id>/favorites', methods=['GET'])
def get_favorites(user_id):
    user = User.query.get(user_id)
    if not user:
        return jsonify({"error": "Usuario no encontrado"}), 404

    favorite_planets = [favorite.planet.serialize()
                        for favorite in user.favorites_planets]
    favorite_characters = [favorite.character.serialize()
                           for favorite in user.favorites_characters]

    return jsonify({
        "user_id": user.id,
        "username": user.username,
        "planets": favorite_planets,
        "characters": favorite_characters
    }), 200

# ENDPOINT DELETE FAVORITE PLANET


@app.route('/users/<int:user_id>/favorite/planet/<int:planet_id>', methods=['DELETE'])
def remove_planet(user_id, planet_id):

    user = User.query.get(user_id)
    if not user:
        return jsonify({"error": "Usuario no encontrado"}), 404

    favorites = FavoritesPlanets.query.filter_by(
        user_id=user.id, planet_id=planet_id).first()

    db.session.delete(favorites)
    db.session.commit()

    return jsonify({"successful": "Planeta eliminado de favoritos"}), 200


# ENDPOINT DELETE FAVORITE CHARACTER
@app.route('/users/<int:user_id>/favorite/character/<int:character_id>', methods=['DELETE'])
def remove_character(user_id, character_id):
    user = User.query.get(user_id)
    if not user:
        return jsonify({"error": "Usuario no encontrado"}), 404

    favorites = FavoritesCharacters.query.filter_by(
        user_id=user.id, character_id=character_id).first()

    db.session.delete(favorites)
    db.session.commit()

    return jsonify({"successful": "Personaje eliminado de favoritos"}), 200


# this only runs if `$ python src/app.py` is executed
if __name__ == '__main__':
    PORT = int(os.environ.get('PORT', 3000))
    app.run(host='0.0.0.0', port=PORT, debug=False)
