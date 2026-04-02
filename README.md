# ZyboChat

ZyboChat is a real-time individual chat application built with Django MVT, Django Channels, SQLite, HTML, CSS, JavaScript, and Bootstrap.

## Features

- Custom user model with unique email
- Register, login, and logout flows
- Authenticated-only access to user list and chat pages
- Private real-time chat using WebSockets
- Message history stored in SQLite
- Online and offline status with last seen
- Read receipts with `✓` and `✓✓`
- Unread message counts on the user list

## Project Structure

- `accounts/`: custom user model, authentication forms, views, and routes
- `chat/`: message model, MVT views, and Channels consumer
- `templates/`: `register.html`, `login.html`, `user_list.html`, `chat.html`
- `static/`: CSS and JavaScript assets
- `zybochat/`: project settings, URL config, ASGI and WSGI entry points

## Installation

1. Create and activate a virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Create your environment file:

```bash
copy .env.example .env
```

## Environment Variables

Important values in `.env`:

- `DJANGO_SECRET_KEY`
- `DJANGO_DEBUG`
- `DJANGO_ALLOWED_HOSTS`
- `DJANGO_CSRF_TRUSTED_ORIGINS`
- `DJANGO_TIME_ZONE`
- `SQLITE_NAME`
- `DJANGO_STATIC_ROOT`

## How To Run

1. Update `.env` with your local values.
2. Apply migrations:

```bash
python manage.py makemigrations
python manage.py migrate
```

3. Start the development server:

```bash
python manage.py runserver
```

4. Open the app in your browser:

```text
http://127.0.0.1:8000/
```

5. Register two users in separate browser sessions and start chatting.

## Production Notes

- Keep `DJANGO_SECRET_KEY` only in `.env`; never hardcode it.
- Set `DJANGO_DEBUG=False` in production.
- Set your real domain in `DJANGO_ALLOWED_HOSTS`.
- Set HTTPS origins in `DJANGO_CSRF_TRUSTED_ORIGINS`.
- Static files are prepared for deployment with WhiteNoise and `STATIC_ROOT`.
- Secure cookie and SSL settings are controlled through `.env`.
- Run `python manage.py collectstatic` before deployment.
- If WebSockets return `404` on `/ws/chat/<id>/`, ensure `daphne` is installed and the app is started through ASGI-aware `runserver`.

## Notes

- WebSocket connections are limited to authenticated users in the consumer.
- Empty messages are blocked in both the browser and the consumer.
- For local development, Channels uses the in-memory channel layer.
