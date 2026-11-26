# EnrollSpace — Django student profile portal
Requires Python 3.10+ and Django 5.2. From this folder:

```sh
python -m venv .venv
```
Activate: Windows PowerShell `.venv\Scripts\Activate.ps1`; Linux/macOS `source .venv/bin/activate`.

```sh
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py createsuperuser
python manage.py runserver
```
Open http://127.0.0.1:8000/ and sign in with the superuser you created. Demo records are fictional. Registration creates a regular account; to authorize a trusted staff member, sign in to `/admin/`, open Users and enable Staff status. Staff can manage all student records in this classroom prototype. Do not enter real student information without institutional approval and additional security review.

## PythonAnywhere
Upload and unzip the project in Files, then open a Bash console. `cd ~/enrollment` (adjust path to actual folder), create a virtualenv with a Python version supported by your web app, activate it and run the install, migrate, seed and createsuperuser commands above. In Web, add a manual configuration web app with the same Python version. Set its virtualenv path to the absolute path of `.venv`. Edit the WSGI configuration file to contain:

```python
import os, sys
path = '/home/YOUR_USERNAME/enrollment'
sys.path.insert(0, path)
os.environ['DJANGO_SETTINGS_MODULE'] = 'portal.settings'
os.environ['DJANGO_DEBUG'] = '0'
os.environ['DJANGO_ALLOWED_HOSTS'] = 'YOUR_USERNAME.pythonanywhere.com'
os.environ['DJANGO_SECRET_KEY'] = 'REPLACE_WITH_A_LONG_RANDOM_SECRET'
from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()
```
Generate a secret using `python -c "import secrets; print(secrets.token_urlsafe(50))"`. Run `python manage.py collectstatic --noinput` in the activated environment. In Web > Static files, map `/static/` to `/home/YOUR_USERNAME/enrollment/staticfiles`. Reload, use HTTPS, and test login and profile navigation. Submit your own deployed URL in Classroom. No hosting account or deployment is included.

## Verification
`python manage.py test` runs registration, login, logout, invalid credential, authorization and student CRUD tests.

## Signup and login troubleshooting
If signup or login reports `no such table: auth_user` or `django_session`, run `python manage.py migrate` from this folder. This creates the database tables required for accounts and sessions; repeat it after pulling new migrations.

A newly registered account will show **Access pending** after login until an administrator enables its Staff status. This is the intended access policy.

Python can run this project without a virtual environment when Django is already installed in the selected Python installation. A virtual environment is recommended to keep this project's dependencies separate. The environment already includes pip; use `python -m venv .venv`, activate it as above, and install requirements with `python -m pip install -r requirements.txt`. Use that same Python to run migrations, tests and the server.
