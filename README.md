# 🐾 PetBuddy

A web application that connects **dog owners** with trusted **pet sitters**. Owners register their dogs, search for sitters by location, price and availability, and send booking requests. Sitters accept or decline them, and both sides are kept informed through in-app notifications.

Team project for the course **Principles of Software Engineering (SI3PSI)** at the School of Electrical Engineering, University of Belgrade, built by **Team A²**. The project followed a full software engineering process, from use case specifications and a prototype through formal review, database design and UML modelling to implementation and testing.

## Features

| Area | What a user can do |
|---|---|
| **Accounts** | Register, log in and out, edit profile; four roles (owner, sitter, moderator, administrator) with role-based access |
| **Dogs** | Owners add, edit and delete their dogs (breed, age, special needs) |
| **Sitter search** | List of sitters ranked by average rating, with **AJAX filtering** (no page reload) by name, city, municipality, price range, availability and experience with special-needs dogs |
| **Sitter profile** | Detailed profile with price per day, average rating and reviews |
| **Booking requests** | Owners send a request for a date range; sitters **accept or decline** it with an AJAX action; owners track the status of every request |
| **Notifications** | The owner is notified automatically when a request is accepted or declined |
| **Dashboard** | A start page adapted to the user's role |

## My role: team leader

I led the team through every phase of the project and was responsible for use cases **5.1–5.4**:

- **5.1 Users:** registration, login, profiles and user types
- **5.2 Dogs:** adding, editing and deleting dogs
- **5.3 Sitters:** listing, filtering and the detailed sitter profile
- **5.4 Booking requests:** sending, receiving, accepting or declining, and tracking status

This included **database modelling**, the **core Django code** (models, views, forms, templates) and the sequence diagram for sending a request.

**Anastasija Đorđević** was responsible for use cases **5.5–5.8** (activity log, ratings and comments, moderation, administration) and for testing.

## Engineering highlights

- **Database-first design.** The relational schema was designed first ([specification](docs/database/Specifikacija%20baze%20podataka.pdf)) and created in MySQL. The Django models were generated from it with `inspectdb` and marked `managed = False`, so Django never changes the schema.
- **Custom test runner.** Django normally cannot create test tables for unmanaged models. `ManagedModelTestRunner` switches them to managed for the duration of the tests, so all 38 tests run against a real test database.
- **Role-based access** with a custom `@uloga_potrebna(...)` decorator on top of Django's built-in authentication.
- **AJAX** for sitter filtering and for accepting or declining requests, which return an HTML fragment or JSON.
- **Integrity in the database:** foreign keys, `UNIQUE` constraints (e.g. one review per booking) and `CHECK` constraints (rating between 1 and 5).

## Tech stack

| Layer | Technology |
|---|---|
| Backend | Python, Django 6 |
| Database | MySQL (8 domain tables) |
| Frontend | Django templates, HTML, CSS, JavaScript (AJAX) |
| Testing | Django `TestCase` (38 unit tests), Selenium WebDriver (9 UI tests) |
| Modelling | UML in StarUML: use case, class and sequence diagrams |

## Documentation

All project documents are in [`docs/`](docs):

| Folder | Contents |
|---|---|
| [`docs/use-cases/`](docs/use-cases) | 30 use case specifications (SSU 5.1.1–5.8.3) |
| [`docs/prototype/`](docs/prototype) | HTML prototype with one page per use case |
| [`docs/formal-review/`](docs/formal-review) | Formal review: inspector logs, meeting report and defect report |
| [`docs/database/`](docs/database) | Database specification and ER model |
| [`docs/uml/`](docs/uml) | UML diagrams as images and StarUML (`.mdj`) files |

### Use case diagram
![Use case diagram](docs/uml/01_slucajevi_upotrebe.png)

### Class diagram
![Class diagram](docs/uml/02_klase.png)

### Database model
![Database model](docs/database/Model%20baze%20podataka.png)

## Getting started

### Prerequisites
- Python 3.12+
- MySQL 8

### Installation

```bash
git clone https://github.com/andjelanasta/petbuddy.git
cd petbuddy/app

python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

Create the database with the domain tables and demo data, then add Django's own tables and the login accounts:

```bash
mysql -u root -p < ../database/petbuddy_baza.sql
python manage.py migrate
python manage.py napuni_bazu      # creates login accounts for the demo users
python manage.py runserver
```

Open http://127.0.0.1:8000.

The database user is `root` with an empty password by default. Set `DB_USER` and `DB_PASSWORD` to change this, and `DJANGO_SECRET_KEY` outside local development.

### Demo accounts

Usernames are the part of the e-mail address before `@`.

| Role | Username | Password |
|---|---|---|
| Owner | `milan` | `lozinka123` |
| Sitter | `nikola` | `lozinka123` |
| Administrator | `admin` | `admin1234` |

## Running the tests

**Unit and integration tests** (38: models and views):
```bash
python manage.py test petbuddy.tests
```

**Selenium UI tests** (9: registration, login and logout, adding a dog, AJAX filtering, sending and accepting a request). They need the app to be running and Google Chrome installed:
```bash
python manage.py runserver        # in one terminal
python -m unittest discover -s petbuddy/selenium_testovi -p "test_*.py"   # in another
```
Set `HEADLESS=0` to watch the browser, or `PETBUDDY_URL` to test a different address.

## Project structure

```
petbuddy/
├── app/                          # Django project
│   ├── djangoproject/            # settings, URLs
│   └── petbuddy/                 # the application
│       ├── models.py             # 8 domain models (managed = False)
│       ├── views.py, forms.py, urls.py
│       ├── templates/, static/
│       ├── management/commands/napuni_bazu.py   # creates accounts and demo data
│       ├── test_runner.py        # ManagedModelTestRunner
│       ├── tests/                # unit tests
│       └── selenium_testovi/     # UI tests
├── database/petbuddy_baza.sql    # schema and demo data
└── docs/                         # specifications, prototype, review reports, UML
```

## Team A²

- **Anđela Nastasijević** ([@andjelanasta](https://github.com/andjelanasta)): team leader; use cases 5.1–5.4, database, core Django code
- **Anastasija Đorđević**: use cases 5.5–5.8, testing
