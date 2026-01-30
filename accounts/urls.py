from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),   # use custom login_view
    path('logout/', views.custom_logout, name='logout'),

]
