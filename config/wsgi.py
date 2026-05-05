"""
WSGI config for AgriPet Livestock & Pet Store System.

It exposes the WSGI callable as a module-level variable named ``application``.
Gunicorn uses this entry point to serve the application.

https://docs.djangoproject.com/en/6.0/howto/deployment/wsgi/
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

application = get_wsgi_application()
