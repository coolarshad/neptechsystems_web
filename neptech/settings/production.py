import os

from .base import *  # noqa: F401,F403

DEBUG = False

# Everything that must survive a re-clone lives outside the repo:
# database, uploaded media and the generated secret key.
DATA_DIR = os.getenv("NEPTECH_DATA_DIR", os.path.join(os.path.expanduser("~"), "neptech_data"))
os.makedirs(DATA_DIR, exist_ok=True)

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": os.getenv("DATABASE_PATH", os.path.join(DATA_DIR, "db.sqlite3")),
    }
}
MEDIA_ROOT = os.path.join(DATA_DIR, "media")


def _secret_key():
    """SECRET_KEY env var, else a random key generated once and kept in DATA_DIR."""
    if os.getenv("SECRET_KEY"):
        return os.environ["SECRET_KEY"]
    path = os.path.join(DATA_DIR, "secret_key.txt")
    if not os.path.exists(path):
        from django.core.management.utils import get_random_secret_key

        with open(path, "w") as fh:
            fh.write(get_random_secret_key())
        os.chmod(path, 0o600)
    with open(path) as fh:
        return fh.read().strip()


SECRET_KEY = _secret_key()

CANONICAL_HOST = os.getenv("CANONICAL_HOST", "neptechsystems.com")
ALLOWED_HOSTS = [CANONICAL_HOST, "www." + CANONICAL_HOST, "localhost", "127.0.0.1"]
ALLOWED_HOSTS += [h.strip() for h in os.getenv("EXTRA_ALLOWED_HOSTS", "").split(",") if h.strip()]
CSRF_TRUSTED_ORIGINS = ["https://" + CANONICAL_HOST, "https://www." + CANONICAL_HOST]

# HTTPS (cPanel / LiteSpeed terminates TLS in front of the app)
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = "strict-origin-when-cross-origin"
X_FRAME_OPTIONS = "SAMEORIGIN"

# Email: the cPanel mailbox, e.g. no-reply@neptechsystems.com.
# Set these under Setup Python App > Environment variables.
EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
EMAIL_HOST = os.getenv("EMAIL_HOST", "mail.neptechsystems.com")
EMAIL_PORT = int(os.getenv("EMAIL_PORT", "465"))
EMAIL_HOST_USER = os.getenv("EMAIL_HOST_USER", "no-reply@neptechsystems.com")
EMAIL_HOST_PASSWORD = os.getenv("EMAIL_HOST_PASSWORD", "")
EMAIL_USE_SSL = os.getenv("EMAIL_USE_SSL", "true" if EMAIL_PORT == 465 else "false").lower() == "true"
EMAIL_USE_TLS = not EMAIL_USE_SSL and EMAIL_PORT == 587
EMAIL_TIMEOUT = 20

LOGGING["handlers"]["file"] = {  # noqa: F405
    "class": "logging.FileHandler",
    "filename": os.path.join(DATA_DIR, "site.log"),
}
LOGGING["loggers"]["website"]["handlers"] = ["file"]  # noqa: F405
LOGGING["loggers"]["django.request"] = {"handlers": ["file"], "level": "ERROR"}  # noqa: F405
