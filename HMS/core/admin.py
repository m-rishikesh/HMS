from django.contrib import admin
from core.models import StudentProfile,FeePayment,Complaints,Warden,Room,RoomChangeRequest,Notification
# Register your models here.

admin.site.register(StudentProfile)
admin.site.register(FeePayment)
admin.site.register(Complaints)
admin.site.register(Warden)
admin.site.register(Room)
admin.site.register(RoomChangeRequest)
admin.site.register(Notification)
