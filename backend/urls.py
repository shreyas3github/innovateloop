from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

urlpatterns = [
    # ==================== FRONTEND PAGES ====================
    # All frontend template views (no /api/ prefix)
    # NOTE: Must be BEFORE Django admin to avoid /admin/ prefix conflict
    path('', include('jobportal.frontend_urls')),
    
    # Django Admin
    path('django-admin/', admin.site.urls),
    
    # ==================== BACKEND API ONLY ====================
    # All API endpoints are under /api/ prefix
    path('api/', include('jobportal.api_urls')),
    
    # JWT Token endpoints
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
]

# Serve static and media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATICFILES_DIRS[0] if settings.STATICFILES_DIRS else None)
