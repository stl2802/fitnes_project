from decouple import config

from .base import *

DEBUG = False

# Важно: указывай явно хосты!
ALLOWED_HOSTS = config('ALLOWED_HOSTS', default='localhost,127.0.0.1').split(',')

# Секретный ключ — из .env
SECRET_KEY = config('SECRET_KEY')

# База данных — MySQL
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': config('MYSQL_DATABASE'),
        'USER': config('MYSQL_USER'),
        'PASSWORD': config('MYSQL_PASSWORD'),
        'HOST': config('DB_HOST'),  # db (имя сервиса в docker-compose)
        'PORT': config('DB_PORT', default='3306'),
        'OPTIONS': {
            'init_command': "SET sql_mode='STRICT_TRANS_TABLES'",
            'charset': 'utf8mb4',
        },
        'TEST': {
            'charset': 'utf8mb4',
        },
    }
}

# Безопасность
SECURE_BROWSER_XSS_FILTER = True
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_SECONDS = 31536000
SECURE_REDIRECT_EXEMPT = []
SECURE_SSL_REDIRECT = False  # Включи, если будет HTTPS
USE_X_FORWARDED_HOST = True
USE_X_FORWARDED_PORT = True

# Статика
STATIC_ROOT = '/static'  # Куда собирать collectstatic
MEDIA_ROOT = '/media'  # Куда класть загрузки

# Email — в продакшене настрой отдельно
# EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
