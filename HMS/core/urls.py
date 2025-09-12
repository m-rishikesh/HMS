from django.urls import path
from django.contrib import admin
from core.views import (
    RegisterStudentView,
    LoginFormView,
    StudentDetailView,
    StudentDashboardView,
    StudentFeeDetails,
    ReceiptView,
    ComplaintsView,
    ResolveComplaintView,
    UnResolveComplaintView
)
urlpatterns = [
    path('admin/', admin.site.urls,name='adminpanel'),
    path('register',RegisterStudentView.as_view(),name='registerurl'),
    path('',LoginFormView.as_view(),name='homeurl'), # password : aX6J47 , IfGOrc
    path('student_dashboard/',StudentDashboardView.as_view(),name='student_dashboard'),
    path('profile/',StudentDetailView.as_view(),name='student_profile'),
    path('fees/',StudentFeeDetails.as_view(),name='fee_details'),
    path('fees/receipt/<int:pk>/',ReceiptView.as_view(),name='receipt'),
    path('complaints/',ComplaintsView.as_view(),name='complaints_std'),
    path('complaints/<int:pk>/resolve/', ResolveComplaintView.as_view(), name='resolve_complaint'),
    path('complaints/<int:pk>/unresolve/', UnResolveComplaintView.as_view(), name='unresolve_complaint'),
]