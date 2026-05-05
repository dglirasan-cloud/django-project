"""
URL configuration for AgriPet Livestock & Pet Store System.
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

# Customise the admin site header/title
admin.site.site_header = '🏪 Livestock & AgriPet Store System'
admin.site.site_title = 'Store Admin'
admin.site.index_title = 'Welcome to Store Management'

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('store.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
