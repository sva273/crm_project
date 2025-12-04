# 🚀 CRM System

[![GitHub stars](https://img.shields.io/github/stars/sva273/crm_project.svg?style=social&label=Star)](https://github.com/sva273/crm_project)
[![GitHub forks](https://img.shields.io/github/forks/sva273/crm_project.svg?style=social&label=Fork)](https://github.com/sva273/crm_project/fork)

Modern Customer Relationship Management (CRM) system built with Django, featuring deals, tasks, and analytics.

⭐ **If you like this project, please give it a star on GitHub!** ⭐

## 📋 Features

- ✅ Client management (Leads/Contacts)
- ✅ Deal management with kanban board
- ✅ Task calendar
- ✅ Activity history
- ✅ Role-based system (admin, manager, viewer)
- ✅ REST API
- ✅ Modern responsive design
- ✅ Charts and analytics

## 🛠️ Installation

### 1. Clone the repository

```bash
git clone https://github.com/sva273/crm_project.git
cd crm_project
```

### 2. Create virtual environment

```bash
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate  # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create `.env` file from example:

```bash
cp .env.example .env
```

Fill in required variables in `.env`:
- `SECRET_KEY` - Django secret key (required!)
- `DEBUG=True` - debug mode
- `ALLOWED_HOSTS=localhost,127.0.0.1` - allowed hosts

**Generate SECRET_KEY:**
```bash
python manage.py shell -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

### 5. Apply migrations

```bash
python manage.py migrate
```

### 6. Create superuser

```bash
python manage.py createsuperuser
```

### 7. Populate with test data (optional)

```bash
python manage.py fill_db
```

### 8. Run development server

```bash
python manage.py runserver
```

Open browser: http://127.0.0.1:8000

## ⚙️ Configuration

All settings are in `.env` file. Required variables:
- `SECRET_KEY` - Django secret key
- `DEBUG` - debug mode (True/False)
- `ALLOWED_HOSTS` - allowed hosts

Optional: `TIME_ZONE`, `LANGUAGE_CODE`, database settings (PostgreSQL).

If `.env` file or required variables are missing, the application will show a clear message with instructions.

## 📁 Project Structure

```
crm_project/
├── crm/              # Main CRM application
├── accounts/         # User management
├── api/              # REST API
├── templates/        # HTML templates
├── static/           # Static files
├── .env              # Environment variables (not in git)
├── .env.example      # Example .env file
└── manage.py         # Django management script
```

## 🔐 User Roles

- **admin** - Full access to all features
- **manager** - Manage own clients and deals
- **viewer** - Read-only access

## 📚 API

REST API is available at: `/api/`

- `/api/clients/` - Clients
- `/api/deals/` - Deals
- `/api/tasks/` - Tasks
- `/api/activities/` - Activity history

## 🧪 Testing

```bash
python manage.py test
```

## ⭐ Project Support

If this project was helpful, please give it a star ⭐ on GitHub - it helps the project grow!

[![Star History Chart](https://api.star-history.com/svg?repos=sva273/crm_project&type=Date)](https://star-history.com/#sva273/crm_project&Date)

## 📝 License

MIT

## 🤝 Support

If you encounter issues:

1. Check if `.env` file exists
2. Make sure all required variables are filled
3. Check error logs

## 🚨 Common Errors

**".env file not found"** → Create `.env` from `.env.example` and fill in `SECRET_KEY`

**"SECRET_KEY not found"** → Add `SECRET_KEY=...` to `.env`

**"ModuleNotFoundError: No module named 'django'"** → Install dependencies: `pip install -r requirements.txt`
