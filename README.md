# Social Bookmarking Site

A Django-based social bookmarking application that allows users to save, organize, search, and share bookmarks. Users can manage bookmark visibility, follow other users, browse bookmarks by tag, and view a shared feed of public bookmarks from the people they follow.

## Features

- **User authentication:** Register, log in, and log out. New users are logged in automatically after registering.
- **Bookmark management:** Create, view, edit, and delete bookmarks. The detail page shows Edit and Delete for the owner and a Follow button for other users.
- **Public and private bookmarks:** Control bookmark visibility, and switch it with one click using the visibility toggle (no page reload).
- **Tags:** Organize bookmarks using tags, with lowercase normalization and duplicate prevention. Every tag links to its own tag page.
- **Tag pages:** View all bookmarks with a given tag. Visitors see only public bookmarks; signed-in users also see their own private ones.
- **User profiles:** Automatically create a profile for each new user.
- **Follow system:** Discover users and follow or unfollow them.
- **Shared feed:** View public bookmarks from followed users.
- **Search:** Search your own private bookmarks plus all public bookmarks. It matches title, description, URL, and tags, and in a multi-word query every word must match.
- **HTML bookmark import:** Import bookmarks from browser export files using BeautifulSoup, with file validation and duplicate handling. Tags (Firefox and Pinboard exports include them; Chrome does not), descriptions, and visibility are read from the file. Imported bookmarks are private unless the file says `PRIVATE="0"`.
- **Pagination:** Paginate bookmark lists, search results, public bookmarks, the shared feed, the users page, and tag pages.
- **HTMX interactions:** Follow/unfollow, the visibility toggle, and keyboard shortcuts update the page without a full reload. HTMX is served from the project's static files, so no CDN is needed. If a request fails, an error message is shown.
- **Keyboard shortcuts:** Press `/` to focus the search box, `n` for a new bookmark, `m` for My Bookmarks, and `f` for the shared feed. Shortcuts do not fire while typing in a field or with Shift/Ctrl held, and `n`, `m`, and `f` only work when logged in.
- **Custom template filter:** Display bookmark domains (without `www.`) using the `domain_name` filter.
- **Admin:** Bookmarks, tags, and profiles have list columns, filters, and search in the Django admin.

## Technologies Used

- Python 3.12 or newer
- Django 6.1.4
- PostgreSQL
- Psycopg
- HTML and CSS
- JavaScript
- HTMX
- BeautifulSoup 4

## Requirements

- Python 3.12 or newer
- PostgreSQL, installed and running
- An empty PostgreSQL database already created for the project

## Project Setup

### 1. Clone the repository

```bash
git clone https://github.com/AlishbaRiaz04/social_bookmarking_site.git
cd social_bookmarking_site
```

### 2. Create and activate a virtual environment

Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
pip install -r requirements.txt
```

### 4. Configure environment variables

Copy the example file and fill in your own values:

```powershell
copy .env.example .env
```

The `.env` file needs these variables:

```env
SECRET_KEY=your-secret-key
DEBUG=True
DB_NAME=your-database-name
DB_USER=your-database-user
DB_PASSWORD=your-database-password
DB_HOST=localhost
DB_PORT=5432
```

- Set `DEBUG=True` for local use. With `DEBUG=False`, the development server does not serve static files, so the CSS and JavaScript will not load.
- Generate a secret key with:

  ```powershell
  python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
  ```

- Make sure PostgreSQL is running and the database named in `DB_NAME` exists.

**Never commit your `.env` file or expose your secret key.**

### 5. Apply database migrations

```powershell
python manage.py migrate
```

### 6. Create a superuser (optional)

```powershell
python manage.py createsuperuser
```

### 7. Run the development server

```powershell
python manage.py runserver
```

Open the application at:

http://127.0.0.1:8000/

## Running Tests

Run the complete automated test suite:

```powershell
python manage.py test --noinput
```

Run Django's system check and confirm there are no missing migrations:

```powershell
python manage.py check
python manage.py makemigrations --check
```

## Project Structure

```text
social_bookmarking_site/
│
├── bookmarks/
│   ├── migrations/
│   ├── static/
│   │   └── bookmarks/
│   │       ├── css/
│   │       └── js/
│   ├── templates/
│   │   └── bookmarks/
│   │       └── partials/
│   ├── templatetags/
│   ├── tests/
│   ├── admin.py
│   ├── apps.py
│   ├── forms.py
│   ├── models.py
│   ├── signals.py
│   ├── urls.py
│   ├── utils.py
│   └── views.py
│
├── config/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
│
├── .env.example
├── .gitattributes
├── .gitignore
├── manage.py
├── requirements.txt
└── README.md
```

## Where the learning goals are used

- **HTMX partial updates:** follow/unfollow, the visibility toggle, and keyboard shortcuts (`templates/bookmarks/partials/`, `static/bookmarks/js/`).
- **Q objects:** `search_bookmarks` combines the visibility rule with per-word matching.
- **Custom template filter:** `domain_name` in `templatetags/bookmark_filters.py`.
- **Follow/unfollow:** `Profile.following`, a self-referential ManyToManyField.
- **HTML parsing:** `parse_bookmarks_html` in `utils.py` (BeautifulSoup).
- **Pagination:** bookmark lists, search, shared feed, users, and tag pages.

## Notes

- This project is configured for PostgreSQL.
- The `.env` file is required for database credentials and the Django secret key.
- The development server is intended for local development, not production deployment.
- With `DEBUG=False`, `runserver` does not serve static files. A production deployment would need its own static file serving.
- URL fragments are preserved during URL normalization, so URLs with different fragments are treated as distinct bookmarks.
