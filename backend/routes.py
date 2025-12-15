from flask import Blueprint, jsonify, request
from auth import role_required
from models import db, users, cars, reservations, rentals, payments
from datetime import datetime
from flask_jwt_extended import jwt_required, get_jwt_identity
import os
from flask import current_app
from flask import url_for


api = Blueprint('api', __name__)


UPLOAD_FOLDER = 'static/images'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS




# --- USERS ---


@api.route('/users', methods=['GET'])
@role_required('Admin')
def get_all_users():
    all_users = users.query.all()
    return jsonify([{
        'id_uzytkownika': u.id_uzytkownika,
        'login_uzytkownika': u.login_uzytkownika,
        'email': u.email,
        'imie': u.imie,
        'nazwisko': u.nazwisko,
        'tel': u.tel,
        'data_urodzenia': str(u.data_urodzenia),
        'data_rejestracji': str(u.data_rejestracji)
    } for u in all_users])

@api.route('/users/<int:user_id>', methods=['GET'])
@role_required('Admin')
def get_user_by_id(user_id):
    user = users.query.get(user_id)
    if not user:
        return jsonify({'error': 'Uzytkownik nie znaleziony'}), 404
    return jsonify({
        'id_uzytkownika': user.id_uzytkownika,
        'login_uzytkownika': user.login_uzytkownika,
        'email': user.email,
        'imie': user.imie,
        'nazwisko': user.nazwisko,
        'tel': user.tel,
        'data_urodzenia': str(user.data_urodzenia),
        'data_rejestracji': str(user.data_rejestracji),
        'role' : user.rola
    })

@api.route('/users', methods=['POST'])
@role_required('Admin')
def create_user():
    data = request.get_json()
    new_user = users(
        login_uzytkownika=data['login_uzytkownika'],
        haslo_uzytkownika=data['haslo_uzytkownika'],
        email=data['email'],
        imie=data['imie'],
        nazwisko=data['nazwisko'],
        tel=data['tel'],
        data_urodzenia=datetime.strptime(data['data_urodzenia'], '%Y-%m-%d'),
    )
    db.session.add(new_user)
    db.session.commit()
    return jsonify({'message': 'Uzytkownik utworzony pomyslnie'}), 201


@api.route('/users/<int:user_id>', methods=['PUT'])
@jwt_required()
def update_user(user_id):
  user = users.query.get(user_id)
  if not user:
      return jsonify({'error': 'Uzytkownik nie znaleziony'}), 404
  data = request.get_json()
  for field in ['login_uzytkownika', 'haslo_uzytkownika', 'email', 'imie', 'nazwisko', 'tel', 'rola']:
      if field in data:
          setattr(user, field, data[field])
  db.session.commit()
  return jsonify({'message': 'Uzytkownik zaktualizowany pomyslnie'})


@api.route('/users/<int:user_id>', methods=['DELETE'])
@role_required('Admin')
def delete_user(user_id):
    user = users.query.get(user_id)
    if not user:
        return jsonify({'error': 'Uzytkownik nie znaleziony'}), 404
    db.session.delete(user)
    db.session.commit()
    return jsonify({'message': 'Uzytkownik usuniety pomyslnie'})


# --- CARS ---

@api.route('/cars', methods=['GET'])
def get_all_cars():
    all_cars = cars.query.all()
    return jsonify([{
        'id_pojazdu': c.id_pojazdu,
        'marka': c.marka,
        'model': c.model,
        'nr_rejestracyjny': c.nr_rejestracyjny,
        'rok_produkcji': c.rok_produkcji,
        'cena_doba': c.cena_doba,
        'status_pojazdu': c.status_pojazdu,
        'przebieg': c.przebieg,
        'typ_paliwa': c.typ_paliwa,
        'skrzynia_biegow': c.skrzynia_biegow,
        'zdjecie_pojazdu': url_for('static', filename=f'uploads/{c.zdjecie_pojazdu}', _external=True)
    } for c in all_cars])

@api.route('/cars/<int:car_id>', methods=['GET'])
def get_car_by_id(car_id):
    car = cars.query.get(car_id)
    if not car:
        return jsonify({'error': 'Pojazd nie znaleziony'}), 404

    return jsonify({
        'id_pojazdu': car.id_pojazdu,
        'marka': car.marka,
        'model': car.model,
        'nr_rejestracyjny': car.nr_rejestracyjny,
        'rok_produkcji': car.rok_produkcji,
        'cena_doba': car.cena_doba,
        'status_pojazdu': car.status_pojazdu,
        'przebieg': car.przebieg,
        'typ_paliwa': car.typ_paliwa,
        'skrzynia_biegow': car.skrzynia_biegow,
        'zdjecie_pojazdu': url_for('static', filename=f'uploads/{car.zdjecie_pojazdu}', _external=True)
    })

@api.route('/cars', methods=['POST'])
@role_required('Admin')
def create_car():
    data = request.get_json()
    new_car = cars(**data)
    db.session.add(new_car)
    db.session.commit()
    return jsonify({'message': 'Pojazd utworzony pomyslnie'}), 201


@api.route('/cars/<int:car_id>', methods=['PUT'])
@role_required('Admin')
def update_car(car_id):
  car = cars.query.get(car_id)
  if not car:
      return jsonify({'error': 'Pojazd nie znaleziony'}), 404
  data = request.get_json()
  for key, value in data.items():
      setattr(car, key, value)
  db.session.commit()
  return jsonify({'message': 'Pojazd zaktualizowany pomyslnie'})


@api.route('/cars/<int:car_id>', methods=['DELETE'])
@role_required('Admin')
def delete_car(car_id):
    car = cars.query.get(car_id)
    if not car:
        return jsonify({'error': 'Pojazd nie znaleziony'}), 404
    db.session.delete(car)
    db.session.commit()
    return jsonify({'message': 'Pojazd usuniety pomyslnie'})


# --- RESERVATIONS ---

@api.route('/reservations', methods=['GET'])
@jwt_required()
def get_all_reservations():
    current_user = get_jwt_identity()
    if current_user['rola'] == 'Admin':
        all_res = reservations.query.all()
    else:
        all_res = reservations.query.filter_by(uzytkownik_id=current_user['id']).all()

    return jsonify([{
        'id_rezerwacji': r.id_rezerwacji,
        'uzytkownik_id': r.uzytkownik_id,
        'zarezerwowany_samochod_id': r.zarezerwowany_samochod_id,
        'poczatek_rezerwacji': str(r.poczatek_rezerwacji),
        'koniec_rezerwacji': str(r.koniec_rezerwacji),
        'calkowita_kwota': r.calkowita_kwota,
        'status_rezerwacji': r.status_rezerwacji,
        'data_utworzenia': str(r.data_utworzenia)
    } for r in all_res])

@api.route('/reservations/<int:res_id>', methods=['GET'])
@jwt_required()
def get_reservation_by_id(res_id):
    r = reservations.query.get(res_id)
    if not r:
        return jsonify({'error': 'Rezerwacja nie znaleziona'}), 404

    current_user = get_jwt_identity()
    if current_user['rola'] != 'Admin' and r.uzytkownik_id != current_user['id']:
        return jsonify({'msg': 'Brak dostępu'}), 403

    return jsonify({
        'id_rezerwacji': r.id_rezerwacji,
        'uzytkownik_id': r.uzytkownik_id,
        'zarezerwowany_samochod_id': r.zarezerwowany_samochod_id,
        'poczatek_rezerwacji': str(r.poczatek_rezerwacji),
        'koniec_rezerwacji': str(r.koniec_rezerwacji),
        'calkowita_kwota': r.calkowita_kwota,
        'status_rezerwacji': r.status_rezerwacji,
        'data_utworzenia': str(r.data_utworzenia)
    })

@api.route('/reservations', methods=['POST'])
@jwt_required()
def create_reservation():
    current_user = get_jwt_identity()
    data = request.get_json()
    new_res = reservations(
        uzytkownik_id=current_user,
        zarezerwowany_samochod_id=data['zarezerwowany_samochod_id'],
        poczatek_rezerwacji=datetime.fromisoformat(data['poczatek_rezerwacji']),
        koniec_rezerwacji=datetime.fromisoformat(data['koniec_rezerwacji']),
        calkowita_kwota=data['calkowita_kwota'],
        status_rezerwacji=data['status_rezerwacji']
    )
    db.session.add(new_res)
    db.session.commit()
    return jsonify({
        'message': 'Rezerwacja utworzona pomyślnie',
        'id': new_res.id_rezerwacji
    }), 201


@api.route('/reservations/mine', methods=['GET'])
@jwt_required()
def get_my_reservations():
    current_user = get_jwt_identity()
    my_res = reservations.query.filter_by(uzytkownik_id=current_user['id']).all()
    return jsonify([{
        'id_rezerwacji': r.id_rezerwacji,
        'zarezerwowany_samochod_id': r.zarezerwowany_samochod_id,
        'poczatek_rezerwacji': str(r.poczatek_rezerwacji),
        'koniec_rezerwacji': str(r.koniec_rezerwacji),
        'calkowita_kwota': r.calkowita_kwota,
        'status_rezerwacji': r.status_rezerwacji
    } for r in my_res])


@api.route('/reservations/<int:res_id>', methods=['PUT'])
@jwt_required()
def update_reservation(res_id):
    r = reservations.query.get(res_id)
    if not r:
        return jsonify({'error': 'Rezerwacja nie znaleziona'}), 404
    current_user = get_jwt_identity()

    if r.uzytkownik_id != current_user['id'] and current_user['rola'] != 'ADMIN':
        return jsonify({'msg': 'Brak dostępu'}), 403
    data = request.get_json()
    for key, value in data.items():
        setattr(r, key, value)
    db.session.commit()
    return jsonify({'message': 'Rezerwacja zaktualizowana pomyslnie'})


@api.route('/reservations/<int:res_id>', methods=['DELETE'])
@jwt_required()
def delete_reservation(res_id):
    r = reservations.query.get(res_id)
    if not r:
        return jsonify({'error': 'Rezerwacja nie znaleziona'}), 404
    current_user = get_jwt_identity()
    if r.uzytkownik_id != current_user['id'] and current_user['rola'] != 'ADMIN':
        return jsonify({'msg': 'Brak dostępu'}), 403
    db.session.delete(r)
    db.session.commit()
    return jsonify({'message': 'Rezerwacja usunieta pomyslnie'})

# --- RENTALS ---

@api.route('/rentals', methods=['GET'])
@jwt_required()
def get_all_rentals():
    current_user = get_jwt_identity()
    if current_user['rola'] == 'Admin':
        all_rent = rentals.query.all()
    else:
        all_rent = rentals.query.filter_by(klient_id=current_user['id']).all()

    return jsonify([{
        'id_wypozyczenia': r.id_wypozyczenia,
        'powiazana_rezerwacja_id': r.powiazana_rezerwacja_id,
        'klient_id': r.klient_id,
        'wypozyczony_pojazd_id': r.wypozyczony_pojazd_id,
        'czas_rozpoczecia_wypozyczenia': str(r.czas_rozpoczecia_wypozyczenia),
        'czas_zakonczenia_wypozyczenia': str(r.czas_zakonczenia_wypozyczenia),
        'koszt': r.koszt,
        'status_wypozyczenia': r.status_wypozyczenia
    } for r in all_rent])

@api.route('/rentals/<int:rent_id>', methods=['GET'])
@jwt_required()
def get_rental_by_id(rent_id):
    r = rentals.query.get(rent_id)
    if not r:
        return jsonify({'error': 'Wypozyczenie nie znaleziono'}), 404

    current_user = get_jwt_identity()
    if current_user['rola'] != 'Admin' and r.klient_id != current_user['id']:
        return jsonify({'msg': 'Brak dostępu'}), 403

    return jsonify({
        'id_wypozyczenia': r.id_wypozyczenia,
        'powiazana_rezerwacja_id': r.powiazana_rezerwacja_id,
        'klient_id': r.klient_id,
        'wypozyczony_pojazd_id': r.wypozyczony_pojazd_id,
        'czas_rozpoczecia_wypozyczenia': str(r.czas_rozpoczecia_wypozyczenia),
        'czas_zakonczenia_wypozyczenia': str(r.czas_zakonczenia_wypozyczenia),
        'koszt': r.koszt,
        'status_wypozyczenia': r.status_wypozyczenia
    })

@api.route('/rentals', methods=['POST'])
@jwt_required()
def create_rental():
    current_user = get_jwt_identity()
    data = request.get_json()
    new_rental = rentals(
        powiazana_rezerwacja_id=data.get('powiazana_rezerwacja_id'),
        klient_id=current_user['id'],
        wypozyczony_pojazd_id=data['wypozyczony_pojazd_id'],
        czas_rozpoczecia_wypozyczenia=datetime.fromisoformat(data['czas_rozpoczecia_wypozyczenia']),
        czas_zakonczenia_wypozyczenia=datetime.fromisoformat(data['czas_zakonczenia_wypozyczenia']),
        koszt=data['koszt'],
        status_wypozyczenia=data.get('status_wypozyczenia', 'W trakcie')
    )
    db.session.add(new_rental)
    car = cars.query.get(new_rental.wypozyczony_pojazd_id)
    car.status_pojazdu = "Niedostępny"
    db.session.commit()
    return jsonify({'message': 'Wypozyczenie utworzone pomyslnie'}), 201

@api.route('/rentals/<int:rent_id>', methods=['PUT'])
@jwt_required()
def update_rental(rent_id):
    r = rentals.query.get(rent_id)

    if not r:
        return jsonify({'error': 'Wypozyczenie nie znaleziono'}), 404

    current_user = get_jwt_identity()

    if r.klient_id != current_user['id'] and current_user['rola'] != 'ADMIN':
        return jsonify({'msg': 'Brak dostępu'}), 403
    data = request.get_json()
    for key, value in data.items():
        setattr(r, key, value)
    db.session.commit()
    return jsonify({'message': 'Wypozyczenie zaktualizowane pomyslnie'})


@api.route('/rentals/<int:rent_id>', methods=['DELETE'])
@jwt_required()
def delete_rental(rent_id):
    r = rentals.query.get(rent_id)
    if not r:
        return jsonify({'error': 'Wypozyczenie nie znaleziono'}), 404
    current_user = get_jwt_identity()
    if r.klient_id != current_user['id'] and current_user['rola'] != 'ADMIN':
        return jsonify({'msg': 'Brak dostępu'}), 403
    db.session.delete(r)
    db.session.commit()
    return jsonify({'message': 'Wypozyczenie usuniete pomyslnie'})


# --- PAYMENTS ---
@api.route('/payments', methods=['GET'])
@jwt_required()
def get_all_payments():
    current_user = get_jwt_identity()
    if current_user['rola'] == 'Admin':
        all_p = payments.query.all()
    else:
        all_p = payments.query.join(rentals, payments.powiazane_wypozyczenie_id == rentals.id_wypozyczenia)\
                              .filter(rentals.klient_id == current_user['id']).all()

    return jsonify([{
        'id_platnosci': p.id_platnosci,
        'powiazane_wypozyczenie_id': p.powiazane_wypozyczenie_id,
        'kwota': p.kwota,
        'metoda_platnosci': p.metoda_platnosci,
        'status_platnosci': p.status_platnosci,
        'data_platnosci': str(p.data_platnosci)
    } for p in all_p])


@api.route('/payments/<int:pay_id>', methods=['GET'])
@jwt_required()
def get_payment_by_id(pay_id):
    p = payments.query.get(pay_id)
    if not p:
        return jsonify({'error': 'Platnosc nie znaleziona'}), 404

    current_user = get_jwt_identity()
    if current_user['rola'] != 'Admin':
        rental = rentals.query.get(p.powiazane_wypozyczenie_id)
        if rental.klient_id != current_user['id']:
            return jsonify({'msg': 'Brak dostępu'}), 403

    return jsonify({
        'id_platnosci': p.id_platnosci,
        'powiazane_wypozyczenie_id': p.powiazane_wypozyczenie_id,
        'kwota': p.kwota,
        'metoda_platnosci': p.metoda_platnosci,
        'status_platnosci': p.status_platnosci,
        'data_platnosci': str(p.data_platnosci)
    })

@api.route('/payments', methods=['POST'])
@jwt_required()
def create_payment():
    data = request.get_json()
    print("DATA PAYMENT:", data)
    new_payment = payments(
        rezerwacja_id=data['powiazana_rezerwacja_id'],
        kwota=data['kwota'],
        metoda_platnosci=data.get('metoda_platnosci'),
        status_platnosci=data.get('status_platnosci', 'Nieopłacona')
    )
    db.session.add(new_payment)
    db.session.commit()
    return jsonify({
        'message': 'Płatność utworzona pomyślnie'
    }), 201


@api.route('/payments/<int:pay_id>', methods=['PUT'])
@role_required('Admin')
def update_payment(pay_id):
    p = payments.query.get(pay_id)
    if not p:
        return jsonify({'error': 'Platnosc nie znaleziona'}), 404
    current_user = get_jwt_identity()
    related_rental = rentals.query.get(p.powiazane_wypozyczenie_id)
    if related_rental.klient_id != current_user['id'] and current_user['rola'] != 'ADMIN':
        return jsonify({'msg': 'Brak dostępu'}), 403
    data = request.get_json()
    for key, value in data.items():
        setattr(p, key, value)
    db.session.commit()
    return jsonify({'message': 'Platnosc zaktualizowana pomyslnie'})


@api.route('/payments/<int:pay_id>', methods=['DELETE'])
@role_required('Admin')
def delete_payment(pay_id):
    p = payments.query.get(pay_id)
    if not p:
        return jsonify({'error': 'Platnosc nie znaleziona'}), 404
    current_user = get_jwt_identity()
    related_rental = rentals.query.get(p.powiazane_wypozyczenie_id)
    if related_rental.klient_id != current_user['id'] and current_user['rola'] != 'Admin':
        return jsonify({'msg': 'Brak dostępu'}), 403
    db.session.delete(p)
    db.session.commit()
    return jsonify({'message': 'Platnosc usunieta pomyslnie'})









