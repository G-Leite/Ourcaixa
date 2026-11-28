import os
import secrets
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


def pasta_de_dados() -> Path:
    """Pasta fora do programa: sobrevive a atualizações (RNF03)."""
    custom = os.environ.get("OURCAIXA_DATA_DIR")
    if custom:
        base = Path(custom)
    elif sys.platform == "win32":
        base = Path(os.environ.get("APPDATA", Path.home())) / "Ourcaixa"
    else:
        base = Path.home() / ".local" / "share" / "ourcaixa"
    base.mkdir(parents=True, exist_ok=True)
    return base


DATA_DIR = pasta_de_dados()


def carregar_secret_key() -> str:
    """Gera uma chave única por instalação, em vez de deixá-la no código."""
    arquivo = DATA_DIR / "secret_key.txt"
    if not arquivo.exists():
        arquivo.write_text(secrets.token_urlsafe(50), encoding="utf-8")
    return arquivo.read_text(encoding="utf-8").strip()


SECRET_KEY = carregar_secret_key()
DEBUG = os.environ.get("OURCAIXA_DEBUG") == "1"
ALLOWED_HOSTS = ["127.0.0.1", "localhost"]

INSTALLED_APPS = [
    "django.contrib.contenttypes",
    "django.contrib.staticfiles",
    "django.contrib.messages",
    "django.contrib.sessions",
    "catalogo",
    "estoque",
    "financeiro",
    "relatorios",
    "sistema",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": DATA_DIR / "ourcaixa.sqlite3",
    }
}

LANGUAGE_CODE = "pt-br"
TIME_ZONE = "America/Sao_Paulo"
USE_I18N = True
USE_TZ = True
USE_THOUSAND_SEPARATOR = True

STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
MESSAGE_STORAGE = "django.contrib.messages.storage.cookie.CookieStorage"
SESSION_ENGINE = "django.contrib.sessions.backends.signed_cookies"

# Logs com tamanho limitado (RNF10)
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {"simples": {"format": "%(asctime)s %(levelname)s %(name)s: %(message)s"}},
    "handlers": {
        "arquivo": {
            "class": "logging.handlers.RotatingFileHandler",
            "filename": str(DATA_DIR / "ourcaixa.log"),
            "maxBytes": 1_000_000,
            "backupCount": 2,
            "encoding": "utf-8",
            "formatter": "simples",
        },
    },
    "root": {"handlers": ["arquivo"], "level": "WARNING"},
}

# Segundos sem sinal da página para encerrar o servidor (RF21)
HEARTBEAT_TIMEOUT = int(os.environ.get("OURCAIXA_HEARTBEAT_TIMEOUT", 150))