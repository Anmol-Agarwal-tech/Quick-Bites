from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('core.urls')),  # This maps the root URL to core's URLs
    path('chat/', include('core.urls')),  # Already included above, but keep for clarity
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)