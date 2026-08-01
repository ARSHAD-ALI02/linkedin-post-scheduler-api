# Django framework — Post Scheduler API

A small Django + Django REST Framework backend for scheduling and publishing
social-media posts. Each `Post` carries body content, a target platform, a
lifecycle status (`draft`, `scheduled`, `published`), and a `scheduled_at`
timestamp. Auth is handled via JWT (SimpleJWT).

> **Repository name vs. project name.** The project package on disk is
> `gradebook_api`, while the only app is `posts`. The mismatch is a leftover
> from an earlier "gradebook" iteration that was re-scoped to a post scheduler
> but never fully renamed. See [Limitations](#limitations-known-issues) below.

---

## Table of contents

1. [Background — how this project came about](#background--how-this-project-came-about)
2. [Tech stack](#tech-stack)
3. [Project layout](#project-layout)
4. [Setup and run](#setup-and-run)
5. [API reference](#api-reference)
6. [Running tests](#running-tests)
7. [Configuration / environment variables](#configuration--environment-variables)
8. [Limitations / known issues](#limitations-known-issues)
9. [Challenges faced during development](#challenges-faced-during-development)
10. [Roadmap / possible next steps](#roadmap--possible-next-steps)

---

## Background — how this project came about

This repository started as a hands-on exercise while learning the Django
framework. The original idea was a **gradebook** application — a place for
teachers to store students and scores — and the project was scaffolded with
`django-admin startproject gradebook_api`.

Mid-development, the goal pivoted. The new direction was a lightweight
**post-scheduling API** that could be the back end of a future social-media
client (LinkedIn / Instagram / Facebook). The pivot meant:

- A new `posts` app was created to hold the `Post` model and viewset.
- The `gradebook_api` Django *project* package was kept (renaming it would
  have churned the WSGI/ASGI entry points and the `Procfile` for no real
  benefit at the time). The name is now purely cosmetic.
- The `Post` model and `PostViewSet` were designed to mirror what a real
  scheduler needs: a content payload, a target platform, a status lifecycle
  (`draft` → `scheduled` → `published`), and a `scheduled_at` timestamp.
- JWT authentication (SimpleJWT) was added once the API was exposed under
  `/api/`, so any future front-end client could authenticate without sessions.
- The `Procfile` (`web: gunicorn gradebook_api.wsgi`) and `psycopg2-binary`
  dependency were added to make a Heroku-style deploy path possible, even
  though the app still defaults to a SQLite file for local development.

The result is a small, opinionated API that captures the
*minimum* features needed for a post-scheduler — and nothing more.

---

## Tech stack

| Layer | Choice |
| ----- | ------ |
| Language | Python 3.12 |
| Web framework | Django 6.0.7 |
| API layer | Django REST Framework 3.17.1 |
| Auth | `djangorestframework_simplejwt` 5.5.1 (`PyJWT` 2.13.0) |
| DB (dev) | SQLite (`db.sqlite3`) |
| DB (production target) | PostgreSQL via `psycopg2-binary` 2.9.12 |
| WSGI server | `gunicorn` 26.0.0 |
| Other | `asgiref` 3.12.1, `sqlparse` 0.5.5, `tzdata` 2026.3, `packaging` 26.2 |

---

## Project layout

```
.
├── manage.py
├── requirements.txt
├── Procfile                  # gunicorn entry: gradebook_api.wsgi
├── db.sqlite3                # dev DB (not actually ignored by .gitignore)
├── README.md
├── gradebook_api/            # Django project package (settings, root urls)
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
├── posts/                    # Single Django app
│   ├── __init__.py
│   ├── apps.py
│   ├── admin.py
│   ├── models.py
│   ├── serializers.py
│   ├── views.py
│   ├── tests.py               # empty stub
│   └── migrations/
├── staticfiles/              # Collected static output (ignored by .gitignore)
└── venv/                     # Local virtualenv — should be ignored, see below
```

---

## Setup and run

```bash
# from the project root (the folder containing manage.py)
python -m venv venv

# Windows
venv\Scripts\activate
# macOS / Linux
# source venv/bin/activate

pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser   # optional, for /admin
python manage.py runserver
```

The API is then served at:

- API root: <http://127.0.0.1:8000/api/>
- Admin: <http://127.0.0.1:8000/admin/>
- Token obtain: <http://127.0.0.1:8000/api/token/>
- Token refresh: <http://127.0.0.1:8000/api/token/refresh/>

Authenticate subsequent requests with:

```
Authorization: Bearer <access_token>
```

---

## API reference

The `PostViewSet` is registered on a `DefaultRouter` and mounted at `/api/`.

### Standard CRUD — `mounted at /api/posts/`

| Method | Path                       | Description             |
| ------ | -------------------------- | ----------------------- |
| GET    | `/api/posts/`              | List all posts          |
| POST   | `/api/posts/`              | Create a post           |
| GET    | `/api/posts/{id}/`         | Retrieve a post         |
| PUT    | `/api/posts/{id}/`         | Replace a post          |
| PATCH  | `/api/posts/{id}/`         | Partial update a post   |
| DELETE | `/api/posts/{id}/`         | Delete a post           |

All endpoints require a valid JWT in the `Authorization` header.

### Custom actions

| Method | Path                                            | Description                                              |
| ------ | ----------------------------------------------- | -------------------------------------------------------- |
| POST   | `/api/posts/{id}/publish/`                      | Set the post's `status` to `published`                   |
| POST   | `/api/posts/{id}/schedule/`                     | Set the post's `status` to `scheduled`                   |
| GET    | `/api/posts/filter_by_status/?status=<value>`   | List posts whose `status` matches; defaults to `draft`   |

### Post fields

| Field          | Type                        | Notes                                                        |
| -------------- | --------------------------- | ------------------------------------------------------------ |
| `content`      | `TextField`                 | Required. Body of the post.                                  |
| `scheduled_at` | `DateTimeField`             | Required. When the post should go live.                      |
| `status`       | `CharField(max_length=30)`  | One of `published`, `schedule`, `draft` (default `published`). |
| `created_at`   | `DateTimeField`             | Auto-set on create.                                          |
| `platform`     | `CharField(max_length=30)`  | One of `instagram`, `linkedin`, `facebook` (default `linkedin`). |

> **Note** the `status` choice `'schedule'` (singular) in the model. The
> custom action sets the value to `'scheduled'` (with a trailing `d`).
> These don't match — see [Limitations](#limitations-known-issues).

### Example: obtain a JWT

```bash
curl -X POST http://127.0.0.1:8000/api/token/ \
  -H "Content-Type: application/json" \
  -d '{"username": "<user>", "password": "<pass>"}'
```

### Example: create a post

```bash
curl -X POST http://127.0.0.1:8000/api/posts/ \
  -H "Authorization: Bearer <access_token>" \
  -H "Content-Type: application/json" \
  -d '{
        "content": "Hello world!",
        "scheduled_at": "2026-08-01T10:00:00Z",
        "status": "draft",
        "platform": "linkedin"
      }'
```

### Example: filter by status

```bash
curl "http://127.0.0.1:8000/api/posts/filter_by_status/?status=scheduled" \
  -H "Authorization: Bearer <access_token>"
```

### Example: publish a post

```bash
curl -X POST http://127.0.0.1:8000/api/posts/1/publish/ \
  -H "Authorization: Bearer <access_token>"
```

---

## Running tests

```bash
python manage.py test
```

The `posts/tests.py` module is currently an empty stub — no automated tests
are shipped. See [Limitations](#limitations-known-issues).

---

## Configuration / environment variables

The current `settings.py` is **not** environment-aware. The following values
are hard-coded and must be changed before this project leaves a developer's
laptop:

- `SECRET_KEY` — committed in plain text. **Rotate immediately** if this
  repo is ever pushed to a public location.
- `DEBUG = True` — would surface stack traces and settings to anyone
  hitting a 500.
- `ALLOWED_HOSTS = []` — empty, so deployment would 400 on every request.
- `DATABASES['default']` — points at a PostgreSQL instance with a
  **hard-coded password** (`'0987'`) on `localhost`. Acceptable for local
  iteration, dangerous in version control.

Recommended shape of a future `settings.py`:

```python
import os
SECRET_KEY = os.environ["DJANGO_SECRET_KEY"]
DEBUG = os.environ.get("DJANGO_DEBUG", "0") == "1"
ALLOWED_HOSTS = os.environ.get("DJANGO_ALLOWED_HOSTS", "").split(",")
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": os.environ["DB_NAME"],
        "USER": os.environ["DB_USER"],
        "PASSWORD": os.environ["DB_PASSWORD"],
        "HOST": os.environ.get("DB_HOST", "localhost"),
        "PORT": os.environ.get("DB_PORT", "5432"),
    },
}
```

---

## Limitations / known issues

These are real, observable issues that a reviewer or a future contributor
will hit. They are listed in roughly the order I would fix them.

1. **Hard-coded production-style credentials in `settings.py`.**
   The PostgreSQL password (`'0987'`) and the `SECRET_KEY` are committed.
   Anyone with read access to the repo has the DB password. Both must be
   moved to env vars (see [Configuration](#configuration--environment-variables)).
2. **Mismatched `status` enum values.**
   `models.py` defines `STATUS_CHOICES` with the value `'schedule'` (no
   trailing `d`), but the `schedule` action and `filter_by_status` use
   `'scheduled'`. A post created with `status='scheduled'` will fail
   validation because `'scheduled'` is not in the choices. This is a bug.
3. **No tests.**
   `posts/tests.py` is empty. There is no coverage of the model, the
   serializer, or the three custom actions — all places where the bug above
   could have been caught.
4. **`db.sqlite3` is tracked in git despite being in `.gitignore`.**
   The file was added before the ignore was respected, so it remains in
   history. A clean move is `git rm --cached db.sqlite3` and a commit,
   plus a re-check of any other files that should be ignored.
5. **`venv/` is checked into git.**
   The whole virtualenv directory is present in the working tree (and a
   large portion of it is tracked). It should be deleted, regenerated
   locally, and added to `.gitignore` (it already is, but the directory was
   committed before the rule was in force).
6. **Project package name doesn't match the app.**
   `gradebook_api/` is the project; `posts/` is the only app. The name
   `gradebook_api` is a leftover from the original gradebook idea (see
   [Background](#background--how-this-project-came-about)). Cosmetic, but
   misleading to anyone reading the code.
7. **`filter_by_status` silently ignores invalid input.**
   If the query string omits `status`, the default is `'draft'`. If the
   query string is `status=garbage`, a filter is run that always returns
   an empty list — no 400, no validation message. Could mask client bugs.
8. **No pagination.**
   `PostViewSet` uses DRF defaults; for a small dataset this is fine, but
   it will become a problem as the table grows.
9. **No filtering on `platform` or date ranges.**
   Only `status` is filterable, and only via the custom action. A real
   client would likely want `?platform=linkedin` and
   `?scheduled_at__gte=...` style filters via `django-filter`.
10. **No author / ownership on `Post`.**
    Every authenticated user can read, update, publish, or delete every
    other user's post. There is no `owner = ForeignKey(User, ...)` on the
    model and no per-user permission check on the viewset.
11. **`scheduled_at` is not validated.**
    A post can be created with `scheduled_at` in the past, and the
    `publish`/`schedule` actions don't refuse duplicate transitions.
12. **No scheduler / no background worker.**
    The model and action exist, but nothing actually does anything at the
    `scheduled_at` time. A real scheduler would need Celery / Redis / cron
    that picks up `status='scheduled'` posts whose time has passed and
    flips them to `published`.
13. **No integration with the actual platforms.**
    Instagram, LinkedIn, and Facebook are stored as labels, but the app
    never reaches out to any of them. There is no token store, no OAuth
    flow, no publishing.
14. **The `Procfile` and `psycopg2-binary` are committed but only half-used.**
    The `Procfile` references `gradebook_api.wsgi`, which is fine, but the
    DB settings still point at a local Postgres instance. Without env-var
    indirection the deploy will fail.
15. **No CORS configuration.**
    A browser front-end served from a different origin will not be able to
    call the API. `django-cors-headers` is not installed.

---

## Challenges faced during development

These are the rough edges I actually hit while building this, not a
retrospective list of things I'd do differently.

- **Pivoting mid-project without renaming the package.** Once
  `django-admin startproject gradebook_api` had been run, the project name
  was wired into `manage.py`, `settings.py`, `urls.py`, `wsgi.py`, and
  `asgi.py`. Renaming meant a careful search-and-replace across all of
  those plus the `Procfile`. I chose to leave the package name alone and
  only rename the visible idea, which is why the repo still has the
  `gradebook_api` directory.
- **Choosing between session auth and JWT.** The Django admin still uses
  session auth; the API uses JWT. I had to make sure both were active at
  once, that the admin kept working, and that the API rejected anonymous
  requests. The `REST_FRAMEWORK` defaults in `settings.py` are what
  enforce this — easy to forget when adding a new viewset.
- **Getting the `status` enum right.** DRF will validate against the
  model's `choices`, so any value not in `STATUS_CHOICES` is a 400. I
  accidentally wrote `'schedule'` in the choices but `'scheduled'` in the
  action — the API accepted the action call but rejected any post that
  tried to set the value through the serializer. The fix is one
  character; the diagnosis took longer than it should have.
- **Status default.** `default='published'` for `status` is surprising —
  a brand-new post is "published" by default. It works for the API demo
  but is wrong for a real scheduler where the natural starting state is
  `draft`.
- **The `.gitignore` rules vs. what was already committed.** The repo
  ignores `db.sqlite3`, `venv/`, and `staticfiles/`, but those files
  were added before the rules took effect, so they are still present in
  the index. `git rm --cached` would solve it but was never done.
- **Single-process dev server vs. gunicorn.** The `Procfile` declares
  `gunicorn gradebook_api.wsgi`, but Django's `runserver` is what I
  actually used day-to-day. The mismatch is fine — gunicorn is the
  production target — but it's worth knowing that the two start the
  app slightly differently.
- **No background processing.** Even after a `scheduled` post is in the
  DB, nothing will ever flip it to `published` on its own. That is a
  feature, not a bug, given the project's scope — but anyone reading
  the code should know the loop is not closed.

---

## Roadmap / possible next steps

In rough order of "smallest fix first":

- Move `SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS`, and the DB credentials to
  environment variables. Add a `.env.example`.
- Fix the `STATUS_CHOICES` typo so `'scheduled'` is a valid choice.
- Add a sensible `default='draft'` on `Post.status`.
- Add `owner = ForeignKey(User, on_delete=CASCADE)` and tighten the
  viewset's permissions so users only see their own posts.
- `git rm --cached db.sqlite3` and the already-tracked `venv/` contents;
  regenerate the lockfile.
- Add a `django-filter` integration and pagination on `PostViewSet`.
- Add a Celery + Redis worker that polls for `status='scheduled'` and
  `scheduled_at <= now()`, then flips to `published`.
- Add `django-cors-headers` once there's a front-end to talk to.
- Write tests for the model, the serializer, and the three custom
  actions — at minimum, the `status` enum rounds-trip.
- Add a real README section on the OAuth flows for each platform once
  publishing is actually implemented.
