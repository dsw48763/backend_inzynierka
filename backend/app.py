import flask
from flask import Flask, request, jsonify
from flask_login import LoginManager
from sqlalchemy import text
from sqlalchemy.exc import OperationalError
from config_db import db
from models import *
from routes import api
from auth import auth
from flask_jwt_extended import (
JWTManager, create_access_token,
jwt_required, get_jwt_identity
)
from datetime import timedelta
from flask_cors import CORS


app = Flask(__name__)
CORS(app)

app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=1)
app.config['JWT_SECRET_KEY'] = '8b87f3053ed2ac10a4d10122fbb629af'
app.config['DEBUG'] = False
app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql+psycopg2://postgres:haslo@localhost:5432/car_rent'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = 'rYPb&/GWmV=I>(QmZ:jNyMapo}Tz^9eG.egAZ0|j1>6tTgF-%"2OM`%OF]ux'
# bcrypt = Bcrypt(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

db.init_app(app)
jwt = JWTManager(app) #Tworzenie instancji JWTManager

with app.app_context():
    try:
        db.session.execute(text('SELECT 1'))
        print("✅ Połączenie z bazą działa poprawnie!")
    except OperationalError as e:
        print("❌ Błąd połączenia z bazą:", e)
    db.create_all()
    print("✅ Tabele zostały utworzone w bazie danych.")

app.register_blueprint(api, url_prefix="/api")
app.register_blueprint(auth, url_prefix='/auth')

if __name__ == "__main__":
    app.run(debug=False)

# @app.route("/", methods=["POST", "GET"])
# def index():
#     print("Server is running", flask.request.remote_addr)
#     return "OK", 200

# @app.route('/register', methods=['POST'])
# def register():
#     data = request.get_json()
#     new_user = users(
#         login_uzytkownika=data['login_uzytkownika'],
#         haslo_uzytkownika= bcrypt.generate_password_hash(data['haslo_uzytkownika']).decode('utf-8'),
#         email=data['email'],
#         imie=data['imie'],
#         nazwisko=data['nazwisko'],
#         tel=data['tel'],
#         data_urodzenia=datetime.strptime(data['data_urodzenia'], '%Y-%m-%d'),
#         data_rejestracji=datetime.today().strftime("%Y-%m-%d")
#     )
#     db.session.add(new_user)
#     db.session.commit()
#     return jsonify({'message': 'Uzytkownik utworzony pomyslnie'}), 201
#
