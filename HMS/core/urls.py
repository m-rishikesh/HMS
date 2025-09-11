from django.urls import path
from django.contrib import admin
from core.views import RegisterStudentView,LoginFormView
urlpatterns = [
    path('admin/', admin.site.urls,name='adminpanel'),
    path('register',RegisterStudentView.as_view(),name='registerurl'),
    path('',LoginFormView.as_view(),name='homeurl')
]