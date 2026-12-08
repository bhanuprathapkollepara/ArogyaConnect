# ArogyaConnect

ArogyaConnect is a Django-based digital healthcare platform connecting **Patients**, **Doctors**, and **Hospitals** in a single web application, with role-based registration, location hierarchy management, workspace dashboards, and a health assistant chatbot module.

---

## Project Structure

```text
ArogyaConnect/
├── .env.example
├── .gitignore
├── README.md
├── postman/
└── mainapp/
    ├── manage.py
    ├── requirements.txt
    ├── config/                         # Project configuration package
    │   ├── __init__.py
    │   ├── asgi.py
    │   ├── settings.py
    │   ├── urls.py
    │   └── wsgi.py
    ├── apps/                           # Django applications
    │   ├── __init__.py
    │   ├── core/                       # Landing, About, Contact, shared constants/mixins, locations
    │   │   ├── admin.py
    │   │   ├── apps.py
    │   │   ├── constants.py
    │   │   ├── forms.py
    │   │   ├── mixins.py
    │   │   ├── models.py
    │   │   ├── services.py
    │   │   ├── tests.py
    │   │   ├── urls.py
    │   │   ├── views.py
    │   │   └── migrations/
    │   ├── accounts/                   # Role-based signup, email login, logout, dashboard
    │   │   ├── admin.py
    │   │   ├── apps.py
    │   │   ├── forms.py
    │   │   ├── models.py
    │   │   ├── services.py
    │   │   ├── tests.py
    │   │   ├── urls.py
    │   │   ├── views.py
    │   │   └── migrations/
    │   └── chatbot/                    # Health assistant views & ML pipeline stubs
    │       ├── admin.py
    │       ├── apps.py
    │       ├── models.py
    │       ├── tests.py
    │       ├── urls.py
    │       ├── views.py
    │       ├── migrations/
    │       └── ml/
    │           ├── __init__.py
    │           ├── predict.py
    │           ├── preprocessing.py
    │           └── train_model.py
    ├── static/
    │   ├── css/
    │   │   ├── base.css
    │   │   ├── accounts/
    │   │   │   ├── auth.css
    │   │   │   ├── dashboard.css
    │   │   │   └── signup.css
    │   │   ├── chatbot/
    │   │   │   └── chat.css
    │   │   └── core/
    │   │       ├── home.css
    │   │       └── pages.css
    │   ├── images/
    │   └── js/
    │       └── accounts/
    │           ├── login.js
    │           └── signup.js
    └── templates/
        ├── base.html
        ├── includes/
        │   ├── messages.html
        │   └── navbar.html
        ├── accounts/
        │   ├── dashboard.html
        │   ├── login.html
        │   └── signup.html
        ├── chatbot/
        │   └── chat.html
        └── core/
            ├── about.html
            ├── contact.html
            └── home.html
```

---

## Setup & Running Locally

1. **Create and activate the virtual environment** (from the repository root):
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r mainapp/requirements.txt
   ```

2. **Configure environment variables**:
   Copy `.env.example` to `.env` in the repository root and set your values:
   ```bash
   cp .env.example .env
   ```
   Supported variables:
   - `DJANGO_SECRET_KEY`
   - `DJANGO_DEBUG` (`True` or `False`)
   - `DJANGO_ALLOWED_HOSTS` (comma-separated)
   - `DB_ENGINE` (defaults to `django.db.backends.mysql`)
   - `DB_NAME` (defaults to `ArogyaConnect`)
   - `DB_USER` (defaults to `root`)
   - `DB_PASSWORD`
   - `DB_HOST` (defaults to `localhost`)
   - `DB_PORT` (defaults to `3306`)

3. **Apply migrations and run the development server**:
   ```bash
   cd mainapp
   python manage.py migrate
   python manage.py runserver
   ```

4. **Run system checks and tests**:
   ```bash
   cd mainapp
   DB_ENGINE=django.db.backends.sqlite3 DB_NAME=:memory: python manage.py check
   DB_ENGINE=django.db.backends.sqlite3 DB_NAME=:memory: python manage.py test apps
   ```

---

## Coding Conventions

- **Class-Based Views (CBVs)**: All views inherit from Django CBVs (`FormView`, `TemplateView`, `LoginView`, `LogoutView`) with `LoginRequiredMixin` for authenticated routes.
- **Separation of Concerns**:
  - `forms.py` handles input cleaning and validation.
  - `services.py` handles hierarchical location queries/creation and atomic user/profile registration.
  - `mixins.py` and `constants.py` centralize shared role handling (`AccountRole`, `RoleContextMixin`).
- **URL Namespaces**: Routes are namespaced as `core:*`, `accounts:*`, and `chatbot:*` and referenced via `{% url %}` / `reverse` / `reverse_lazy`.
- **Templates & Static Assets**: Page templates extend `templates/base.html`, and CSS/JavaScript live under `mainapp/static/` rather than inline `<style>` or `<script>` tags.

---

## Change Log

### 2026-12-08
- **Project Restructuring & Naming Conventions**:
  - Renamed `mainapp/mainapp/` to `mainapp/config/` and updated `manage.py`, `config/wsgi.py`, and `config/asgi.py` to use `DJANGO_SETTINGS_MODULE="config.settings"`.
  - Moved `core`, `accounts`, and `chatbot` into `mainapp/apps/` with `AppConfig.name` set to `apps.<app>` and `AppConfig.label` kept as `<app>` to preserve existing database migrations.
  - Removed unused `core/serializers.py` and empty `apps/chatbot/templates/` and `static/javascript/` directories.
- **Configuration & Security (`config/settings.py`, `.env.example`)**:
  - Replaced hardcoded `SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS`, and MySQL password with environment variable / `.env` loading.
  - Added `DB_ENGINE` support (MySQL default, SQLite option for isolated testing) and configured `LOGIN_URL`, `LOGIN_REDIRECT_URL`, `LOGOUT_REDIRECT_URL`, `STATIC_ROOT`, and `MEDIA_ROOT`.
- **Models, Forms, Services, Admin, & Class-Based Views**:
  - `apps/core`: Added `TimeStampedModel` abstract base model (`models.py`), `AccountRole` choices (`constants.py`), `RoleContextMixin` (`mixins.py`), `RoleSelectionForm` (`forms.py`), and `get_location_context` / `get_or_create_pincode_location` (`services.py`). Converted `HomeView` to a `FormView` alongside `AboutView` and `ContactView` (`TemplateView`), and added the `core` URL namespace.
  - `apps/accounts`: Registered `AccountProfileAdmin` (`admin.py`), created `SignupForm` and `EmailLoginForm` (`forms.py`), extracted `register_user_account` and `sync_account_session` (`services.py`), and implemented CBVs `SignupView`, `AccountLoginView`, `AccountLogoutView`, and `DashboardView` under the `accounts` URL namespace.
  - `apps/chatbot`: Added `ChatbotView` (`LoginRequiredMixin, TemplateView`), `apps/chatbot/urls.py` (`chatbot` namespace), wired `/chatbot/` in `config/urls.py`, and added module docstrings in `apps/chatbot/ml/`.
- **Templates & Static Files**:
  - Added `templates/base.html`, `templates/includes/navbar.html`, and `templates/includes/messages.html` with `{% url %}` links and POST-based logout.
  - Moved `templates/home/home.html` to `templates/core/home.html` and fixed its form `action` to submit to `core:home` instead of posting incomplete data directly to signup.
  - Moved `static/css/home/home.css` to `static/css/core/home.css`, removed duplicate CSS rules, and extracted inline styles/scripts from `about.html`, `contact.html`, `login.html`, `signup.html`, and `dashboard.html` into dedicated files under `static/css/` and `static/js/accounts/`.
  - Added `templates/chatbot/chat.html` and `static/css/chatbot/chat.css`.
- **Tests**:
  - Added 13 unit and integration tests across `apps/core/tests.py`, `apps/accounts/tests.py`, and `apps/chatbot/tests.py` covering CBVs, role selection validation, hierarchical location creation, signup, email login, dashboard access control, logout, and chatbot access control.

bhanu