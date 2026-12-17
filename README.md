# Social Bookmarking Site

A Django-based social bookmarking application that allows users to save, organize, search, and share bookmarks. Users can manage bookmark visibility, follow other users, and view a shared feed of public bookmarks from the people they follow.

## Features

- **User authentication:** Register, log in, and log out.
- **Bookmark management:** Create, view, edit, and delete bookmarks.
- **Public and private bookmarks:** Control bookmark visibility.
- **Tags:** Organize bookmarks using tags, with lowercase normalization and duplicate prevention.
- **User profiles:** Automatically create a profile for each new user.
- **Follow system:** Discover users and follow or unfollow them.
- **Shared feed:** View public bookmarks from followed users.
- **Search:** Search public bookmarks by title, description, and tags using Django Q objects.
- **HTML bookmark import:** Import bookmarks from HTML files using BeautifulSoup, with file validation and duplicate handling.
- **Pagination:** Paginate bookmark lists, search results, public bookmarks, and the shared feed.
- **HTMX interactions:** Follow and unfollow users without a full page reload.
- **Keyboard shortcuts:** Press `/` to focus the search field and `n` to open the bookmark creation page.
- **Custom template filter:** Display bookmark domains using a custom Django template filter.

## Technologies Used

- Python
- Django 6.1.4
- PostgreSQL
- Psycopg
- HTML and CSS
- JavaScript
- HTMX
- BeautifulSoup 4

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

Create a `.env` file in the project root.

Add the following variables with your own PostgreSQL database credentials and a newly generated Django secret key:

```env
SECRET_KEY=your-secret-key
DB_NAME=your-database-name
DB_USER=your-database-user
DB_PASSWORD=your-database-password
DB_HOST=localhost
DB_PORT=5432
```

Make sure PostgreSQL is installed and running, and that the configured database exists.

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
python manage.py test
```

Run Django's system check:

```powershell
python manage.py check
```

## Project Structure

```text
social_bookmarking_site/
│
├── bookmarks/
│   ├── migrations/
│   ├── templates/
│   ├── templatetags/
│   ├── tests/
│   ├── apps.py
│   ├── models.py
│   ├── forms.py
│   ├── signals.py
│   ├── urls.py
│   └── views.py
│
├── config/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
│
├── .gitignore
├── manage.py
├── requirements.txt
└── README.md
```

## Notes

- This project is configured for PostgreSQL.
- The `.env` file is required for database credentials and the Django secret key.
- The development server is intended for local development, not production deployment.
