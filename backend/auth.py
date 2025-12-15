from flask import Blueprint, jsonify, request, Flask
from models import db, users, cars, reservations, rentals, payments
from datetime import datetime
from config_db import bcrypt
from flask_jwt_extended import create_access_token, get_jwt_identity, verify_jwt_in_request, get_jwt
from functools import wraps
import psycopg2
import jwt



auth = Blueprint('auth', __name__)

@auth.route('/register', methods=['POST'])
def register():
    data = request.get_json()

    new_user = users(
        login_uzytkownika=data['login_uzytkownika'],
        haslo_uzytkownika= bcrypt.generate_password_hash(data['haslo_uzytkownika']).decode('utf-8'),
        email=data['email'],
        imie=data['imie'],
        nazwisko=data['nazwisko'],
        tel=data['tel'],
        data_urodzenia=datetime.strptime(data['data_urodzenia'], '%Y-%m-%d'),
        data_rejestracji=datetime.today().strftime("%Y-%m-%d")
    )
    db.session.add(new_user)
    db.session.commit()
    return jsonify({'message': 'Uzytkownik utworzony pomyslnie'}), 201


@auth.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    login_request = data['login_uzytkownika']
    password_request = data['haslo_uzytkownika']

    user = users.query.filter_by(login_uzytkownika=login_request).first()

    if not user:
        return jsonify({'message': 'Niepoprawne dane logowania'}), 400

    if not bcrypt.check_password_hash(user.haslo_uzytkownika, password_request):
        return jsonify({'message': 'Niepoprawne dane logowania'}), 400

    access_token = create_access_token(identity=str(user.id_uzytkownika), additional_claims={
        "rola": user.rola
    })

    token = create_access_token(identity=str(user.id_uzytkownika), additional_claims={"rola": user.rola})
    print("TOKEN:", token)

    # dekodowanie bez weryfikacji, żeby zobaczyć payload
    payload = jwt.decode(token, options={"verify_signature": False})
    print("PAYLOAD:", payload)
    print("sub type:", type(payload.get("sub")), "sub value:", payload.get("sub"))

    return jsonify({
        'message': 'Zalogowano pomyślnie',
        'access_token': access_token
    }), 200


def role_required(required_role):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            verify_jwt_in_request()  #sprawdza czy istnieje poprawny token jwt

            claims = get_jwt()  #pobieramy payload tokenu
            user_role = claims.get("rola")  #sprawdzamy role uzytkownika

            #sprawdza czy rola uzytkownika pasuje do wymaganej
            if user_role != required_role:
                return jsonify({'msg': 'Brak dostępu, wymagana rola: ' + required_role}), 403
            return fn(*args, **kwargs)
        return wrapper
    return decorator

