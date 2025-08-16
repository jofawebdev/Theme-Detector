from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.auth import views as auth_views
from .views import home, results, RegisterView, LoginView, logout_view, profile, about

urlpatterns = [
    # Home Theme Detector view: Single endpoint handling both form display (GET) and scan results (POST)
    path('', home, name='home'),

    # About page view
    path('about/', about, name='about'),

    # View for user's scan history
    path('results/<int:scan_id>/', results, name='results'),

    # View for user profile
    path('profile/', profile, name='profile'),

    # User Authentication URLS (Login, Register, Logout, Password Reset)
    path('register/', RegisterView.as_view(), name='register'), # User Registration

    path('login/', LoginView.as_view(), name='login'), # User Login

    path('logout/', logout_view, name='logout'), # User logout

    # Password Reset URLS (Customized for this project under)
    # Step 1: Request reset link
    path('password_reset/', auth_views.PasswordResetView.as_view(template_name='registration/password_reset.html'), name='password_reset'),
]

# Serve media files during development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)