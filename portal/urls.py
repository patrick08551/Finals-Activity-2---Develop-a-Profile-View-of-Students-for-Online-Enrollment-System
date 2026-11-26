from django.urls import path
from django.contrib import admin
from django.contrib.auth import views as auth
from students import views

urlpatterns=[path('register/password-check/',views.password_check,name='password_check'),path('',views.home,name='home'),path('login/',views.PortalLoginView.as_view(),name='login'),path('register/',views.register,name='register'),path('logout/',auth.LogoutView.as_view(),name='logout'),path('students/',views.dashboard,name='dashboard'),path('students/add/',views.edit,name='add'),path('students/<int:pk>/',views.detail,name='detail'),path('students/<int:pk>/edit/',views.edit,name='edit'),path('students/<int:pk>/delete/',views.delete,name='delete'),path('admin/',admin.site.urls)]


