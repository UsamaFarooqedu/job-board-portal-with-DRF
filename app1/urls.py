from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    UserViewSet, JobViewSet, ApplicationViewSet,
    home, register_view, login_view, logout_view,
    job_create, job_detail, dashboard
)

router = DefaultRouter()
router.register(r'users', UserViewSet)
router.register(r'jobs', JobViewSet)
router.register(r'applications', ApplicationViewSet, basename='application')

urlpatterns = [
    # API URLs
    path('api/', include(router.urls)),
    
    # Frontend URLs
    path('', home, name='home'),
    path('register/', register_view, name='register'),
    path('login/', login_view, name='login'),
    path('logout/', logout_view, name='logout'),
    path('dashboard/', dashboard, name='dashboard'),
    path('jobs/create/', job_create, name='job_create'),
    path('jobs/<int:pk>/', job_detail, name='job_detail'),
]
