from django.urls import path
from django.contrib.auth.views import LogoutView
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
    UnResolveComplaintView,
    StudentFeePaymentView,
    RoomChangeRequestView,
    WardenDashboardView,
    RoomChangeRequestWardenView,
    ResolvedRoomChangeRequest,
    RejectedRoomChangeRequest,
    StudentListWardenView,
    StudentDetailWardenView,
    NotificationCreateView,
    ComplaintWardenView,
    ResolvedComplaintWardenView,
    ListNotification
)
urlpatterns = [
    # ADMIN URL's
    path('admin/', admin.site.urls,name='adminpanel'),
    path('logout/', LogoutView.as_view(next_page='homeurl'),name='logout'),
    path('',LoginFormView.as_view(),name='homeurl'), # password : puAHO8 , N6YMo3, aBkukl,OFaXvI,zt3oTv,wKJx0N
    # STUDENT URL's
    path('register',RegisterStudentView.as_view(),name='registerurl'),
    path('student_dashboard/',StudentDashboardView.as_view(),name='student_dashboard'),
    path('profile/',StudentDetailView.as_view(),name='student_profile'),
    path('fees/',StudentFeeDetails.as_view(),name='fee_details'),
    path('fees/receipt/<int:pk>/',ReceiptView.as_view(),name='receipt'),
    path('complaints/',ComplaintsView.as_view(),name='complaints_std'),
    path('complaints/<int:pk>/resolve/', ResolveComplaintView.as_view(), name='resolve_complaint'),
    path('complaints/<int:pk>/unresolve/', UnResolveComplaintView.as_view(), name='unresolve_complaint'),
    path('fees/pay', StudentFeePaymentView.as_view(), name='studentfeepayment'),
    path('roomchange/', RoomChangeRequestView.as_view(), name='roomchange'),
    path("listnotification/", ListNotification.as_view(), name="list_notification"),

    # WARDEN URL's
    path('warden_dashboard/', WardenDashboardView.as_view(), name='warden_dashboard'),
    path('roomchangerequest/', RoomChangeRequestWardenView.as_view(), name='change_room'),
    path('roomchangerequest/<int:pk>/resolve/', ResolvedRoomChangeRequest.as_view(), name='resolved_change_room'),
    path('roomchangerequest/<int:pk>/reject/', RejectedRoomChangeRequest.as_view(), name='reject_change_room'),
    path('student_list/', StudentListWardenView.as_view(), name='student_list'),
    path('student_detail/<str:pk>',StudentDetailWardenView.as_view(),name='student_detail'),
    path("notifications/new/", NotificationCreateView.as_view(), name="notification_create"),
    path("complaint_list/", ComplaintWardenView.as_view(), name="list_complaint"),
    path("complaint_list/<int:pk>/resolve", ResolvedComplaintWardenView.as_view(), name="warden_resolve_complaint"),
    
]