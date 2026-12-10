# FindSpot API

FindSpot is an educational backend project for a housing rental platform in Germany. It provides a REST API for property listings, reservations, reviews, and search analytics.

## Technologies

Python 3.13, Django, Django REST Framework, Simple JWT, django-filter, MySQL 8.4, drf-spectacular (OpenAPI/Swagger), Gunicorn, WhiteNoise, Docker Compose, AWS EC2.

## Features

- Email-based registration and JWT login, refresh and logout.
- Django groups: Landlord and Renter; ownership checks on listing updates/deletion.
- Public listing catalog; landlords manage their own listings and availability.
- Search by title/description; filters for city, district, price, rooms and property type; sorting by price, date and views.
- Reservations with confirmation, rejection, cancellation and status filtering. Only confirmed bookings block overlapping dates. Pending requests expire after 24 hours; up to 3 active pending requests per renter; booking up to 365 days ahead and maximum stay of 30 days.
- Reviews and ratings (1–5) after completed stays, within 30 days of checkout; one review per reservation.
- Search and listing view history, popular queries and popularity-based sorting.

## Architecture

`apps/users`, `apps/listings`, `apps/reservations`, `apps/reviews`: models and serializers, API views, repositories for data access, services for business logic. Shared timestamps are in `apps/base`. Automated API tests are in `tests/`.

## Run with Docker Compose

Prerequisites: Git, Docker Engine, and Docker Compose v2.

```bash
git clone https://github.com/ivanovkristian2000-tech/FindSpot.git
cd FindSpot
```

Create `.env` in the project root (example values below; replace all placeholders with unique secrets):

```dotenv
SECRET_KEY=replace_with_random_secret
DEBUG=False
ALLOWED_HOSTS=localhost,127.0.0.1
MYSQL=True
DB_NAME=findspot
DB_USER=findspot_user
DB_PASSWORD=replace_with_random_password
DB_ROOT_PASSWORD=replace_with_another_random_password
DB_HOST=db
DB_PORT=3306
```

Never commit `.env`, private keys or real credentials.

```bash
docker compose -f compose.deploy.yaml up -d --build
docker compose -f compose.deploy.yaml ps
curl -i http://127.0.0.1:8000/api/listings/
```

The web service applies migrations, creates role groups, collects static files and starts Gunicorn. MySQL data is persisted in a named volume. Use `sudo` before Docker commands if required on your host.

- Swagger UI: `http://127.0.0.1:8000/api/docs/`
- OpenAPI schema: `http://127.0.0.1:8000/api/schema/`
- ReDoc: `http://127.0.0.1:8000/api/redoc/`
- Django admin: `http://127.0.0.1:8000/admin/`

Create an administrator if needed:

```bash
docker compose -f compose.deploy.yaml exec web python manage.py createsuperuser
```

## Main API routes

| Method | Route | Purpose |
| --- | --- | --- |
| POST | `/api/auth/register/`, `/api/auth/login/`, `/api/auth/refresh/`, `/api/auth/logout/` | Authentication |
| GET, POST | `/api/listings/` | Public catalog / create listing |
| GET, PUT, PATCH, DELETE | `/api/listings/{id}/` | Read or manage a listing |
| GET | `/api/listings/my/` | Own listings |
| GET | `/api/listings/history/search/`, `/api/listings/history/views/` | Personal history |
| GET | `/api/listings/popular-searches/` | Popular queries |
| GET, POST | `/api/reservations/` | Own/related reservations, create booking |
| POST | `/api/reservations/{id}/confirm/`, `/reject/`, `/cancel/` | Reservation actions (same reservation prefix) |
| POST | `/api/reviews/` | Create review |
| GET | `/api/reviews/listing/{listing_id}/` | Listing reviews |

Use `Authorization: Bearer <access_token>` for protected endpoints. Public routes do not need a token.

## AWS EC2 deployment

The project was deployed to Amazon Linux 2023 with Docker and Compose. The deployment Compose file binds the application to `127.0.0.1:8000` on the host. MySQL is not exposed publicly. Restrict SSH (TCP 22) to trusted client IPs. For a private demonstration, open an SSH tunnel from your computer:

```bash
ssh -i /path/to/key.pem -N -L 8001:127.0.0.1:8000 ec2-user@EC2_PUBLIC_IP
```

Then use `http://127.0.0.1:8001/api/docs/`. The public EC2 IP may change after stopping and starting the instance. Public HTTPS exposure is not part of this configuration.

Reservation status synchronization:

```bash
docker compose -f compose.deploy.yaml exec -T web python manage.py sync_reservation_statuses
```

On the deployed instance, a systemd timer (`findspot-sync.timer`) invokes this command every 15 minutes. To reproduce it, configure a oneshot systemd service with the project directory as `WorkingDirectory` and the absolute Docker command above as `ExecStart`; set `OnCalendar=*:0/15` and `Persistent=true` in the timer, then enable it with `systemctl enable --now findspot-sync.timer`.

## Tests

With dependencies installed and a separate local test database configured:

```bash
python manage.py check
python manage.py test tests
python manage.py spectacular --file schema.yaml --validate
```

If using MySQL, the local test database user needs permissions to create, use and drop Django's test database (`test_findspot` when the main database is `findspot`). Do not run these commands against a production database with inappropriate privileges. The latest local verification reported 37 passing tests.

## Project status

Educational project. The Docker-based deployment and local API tests were verified; public HTTPS and independent access for other users are not configured in this setup.
