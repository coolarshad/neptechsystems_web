"""
One-step setup / update for cPanel (no terminal needed).

cPanel > Setup Python App > "Execute python script": setup_site.py

Safe to run after every clone or git pull. It:
  1. creates or updates the database (outside the repo, in ~/neptech_data)
  2. creates the site's pages if they don't exist yet (never overwrites edits)
  3. collects static files and sets the site address
  4. creates the "admin" user / sets its password from ADMIN_PASSWORD
  5. sends a test email when SEND_TEST_EMAIL is set

Environment variables (Setup Python App > Environment variables):
  ADMIN_PASSWORD       password for the "admin" login (12+ characters); remove after first run
  EMAIL_HOST_PASSWORD  password of the no-reply@neptechsystems.com mailbox
  SEND_TEST_EMAIL      any value: sends a test email to the enquiry recipients
  SITE_HOSTNAME        defaults to neptechsystems.com
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
sys.path.insert(0, HERE)

# Load Django directly (not via wsgi.py, which cPanel may overwrite)
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "neptech.settings.production")
import django  # noqa: E402

django.setup()

from django.conf import settings  # noqa: E402
from django.contrib.auth import get_user_model  # noqa: E402
from django.core.mail import send_mail  # noqa: E402
from django.core.management import call_command  # noqa: E402

print("Database:", settings.DATABASES["default"]["NAME"])
call_command("migrate", interactive=False, verbosity=0)
print("Migrations: up to date")

call_command("seed_site")
call_command("collectstatic", interactive=False, verbosity=0)
print("Static files: up to date")

from wagtail.models import Page, Site  # noqa: E402

from website.models import SiteSettings  # noqa: E402

site = Site.objects.get(is_default_site=True)
site.hostname = os.environ.get("SITE_HOSTNAME", "neptechsystems.com")
site.port = 443
site.site_name = "NepTech Systems"
site.save()

User = get_user_model()
password = os.environ.get("ADMIN_PASSWORD", "")
admin = User.objects.filter(username="admin").first()
if password and len(password) < 12:
    print("ADMIN_PASSWORD ignored: use 12 or more characters")
elif password:
    if not admin:
        admin = User.objects.create_superuser("admin", SiteSettings.for_site(site).contact_email, password)
        print("Created the admin user")
    else:
        admin.set_password(password)
        admin.save()
        print("Admin password updated (you can remove ADMIN_PASSWORD now)")
elif not admin:
    print("No admin user yet: set ADMIN_PASSWORD and run again")

if os.environ.get("SEND_TEST_EMAIL"):
    to = SiteSettings.for_site(site).recipients
    try:
        send_mail("Test email from neptechsystems.com",
                  "If you can read this, the enquiry form can send email.", None, to)
        print("Test email sent to", ", ".join(to))
    except Exception as exc:  # show the reason in the cPanel output
        print("Test email FAILED:", exc)

# cPanel's "Create Application" can replace the startup file with a template
# that loads itself forever. Detect that and put the correct file back.
WSGI = os.path.join(HERE, "neptech", "wsgi.py")
GOOD_WSGI = '''"""
WSGI entry point. Also the cPanel "Setup Python App" startup file:
  Application startup file: neptech/wsgi.py   Entry point: application
"""
import os
import sys

# Passenger loads this file by path, so put the project root on sys.path.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "neptech.settings.production")

from django.core.wsgi import get_wsgi_application  # noqa: E402

application = get_wsgi_application()
'''
current = open(WSGI).read() if os.path.exists(WSGI) else ""
if "get_wsgi_application" not in current:
    with open(WSGI, "w") as fh:
        fh.write(GOOD_WSGI)
    print("Fixed neptech/wsgi.py (cPanel had replaced it)")

print("Live pages:", Page.objects.live().count())
print("Site address:", site.root_url)
print("Done. Now Stop App and Start App in Setup Python App.")
