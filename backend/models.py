from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timezone

db = SQLAlchemy()


class users(db.Model):
    __tablename__ = 'users'

    id_uzytkownika = db.Column(db.Integer, primary_key=True)
    login_uzytkownika = db.Column(db.String(50), nullable=False, unique=True)
    haslo_uzytkownika = db.Column(db.String(255), nullable=False)
    email = db.Column(db.String(120), nullable=False, unique=True)
    imie = db.Column(db.String(50), nullable=False)
    nazwisko = db.Column(db.String(50), nullable=False)
    tel = db.Column(db.String(20))
    data_urodzenia = db.Column(db.Date, nullable=False)
    data_rejestracji = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    rola = db.Column(db.Enum("Admin", "User", name = "rola"), default="User", nullable=False)

    # Relacje
    rezerwacje = db.relationship('reservations', backref='user', lazy=True)
    wypozyczenia = db.relationship('rentals', backref='user', lazy=True)

    def __repr__(self):
        return f'<User {self.login_uzytkownika}>'


class cars(db.Model):
    __tablename__ = 'cars'

    id_pojazdu = db.Column(db.Integer, primary_key=True)
    marka = db.Column(db.String(50), nullable=False)
    model = db.Column(db.String(50), nullable=False)
    nr_rejestracyjny = db.Column(db.String(10), nullable=False, unique=True)
    rok_produkcji = db.Column(db.Integer, nullable=False)
    cena_doba = db.Column(db.Float, nullable=False)
    status_pojazdu = db.Column(db.Enum('Dostępny', 'Niedostępny', name='status_pojazdu'), default='Dostępny')
    przebieg = db.Column(db.Integer)
    typ_paliwa = db.Column(db.String(20))
    skrzynia_biegow = db.Column(db.String(20))
    zdjecie_pojazdu = db.Column(db.String(255))

    # Relacje
    rezerwacje = db.relationship('reservations', backref='car', lazy=True)
    wypozyczenia = db.relationship('rentals', backref='car', lazy=True)

    def __repr__(self):
        return f'<Car {self.marka} {self.model}>'


class reservations(db.Model):
    __tablename__ = 'reservations'

    id_rezerwacji = db.Column(db.Integer, primary_key=True)
    uzytkownik_id = db.Column(db.Integer, db.ForeignKey('users.id_uzytkownika'), nullable=False)
    zarezerwowany_samochod_id = db.Column(db.Integer, db.ForeignKey('cars.id_pojazdu'), nullable=False)
    poczatek_rezerwacji = db.Column(db.DateTime, nullable=False)
    koniec_rezerwacji = db.Column(db.DateTime, nullable=False)
    calkowita_kwota = db.Column(db.Float, nullable=False)
    status_rezerwacji = db.Column(
        db.Enum('Oczekująca', 'Zarchiwizowana', 'W trakcie', name='status_rezerwacji')
    )
    data_utworzenia = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    # Relacje
    wypozyczenia = db.relationship('rentals', backref='reservation', lazy=True)
    platnosci = db.relationship('payments', backref='reservation', lazy=True)

    def __repr__(self):
        return f'<Reservation {self.id_rezerwacji}>'


class rentals(db.Model):
    __tablename__ = 'rentals'

    id_wypozyczenia = db.Column(db.Integer, primary_key=True)
    powiazana_rezerwacja_id = db.Column(db.Integer, db.ForeignKey('reservations.id_rezerwacji'), nullable=True)
    klient_id = db.Column(db.Integer, db.ForeignKey('users.id_uzytkownika'), nullable=False)
    wypozyczony_pojazd_id = db.Column(db.Integer, db.ForeignKey('cars.id_pojazdu'), nullable=False)
    czas_rozpoczecia_wypozyczenia = db.Column(db.DateTime, nullable=False)
    czas_zakonczenia_wypozyczenia = db.Column(db.DateTime, nullable=False)
    koszt = db.Column(db.Float, nullable=False)
    status_wypozyczenia = db.Column(
        db.Enum('Zarchiwizowane', 'W trakcie', name='status_wypozyczenia'),
        default='W trakcie'
    )

    # Relacja z płatnościami
    platnosci = db.relationship('payments', backref='rental', lazy=True)

    def __repr__(self):
        return f'<Rental {self.id_wypozyczenia}>'


class payments(db.Model):
    __tablename__ = 'payments'

    id_platnosci = db.Column(db.Integer, primary_key=True)
    powiazane_wypozyczenie_id = db.Column(db.Integer, db.ForeignKey('rentals.id_wypozyczenia'))
    rezerwacja_id = db.Column(db.Integer, db.ForeignKey('reservations.id_rezerwacji'), nullable=True)
    kwota = db.Column(db.Float, nullable=False)
    metoda_platnosci = db.Column(db.String(50))
    status_platnosci = db.Column(db.String(20), default='Nieopłacona')
    data_platnosci = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    def __repr__(self):
        return f'<Payment {self.id_platnosci}>'
