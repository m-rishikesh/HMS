from django.contrib import admin
from core.models import StudentProfile,FeePayment,Complaints,Warden
# Register your models here.

admin.site.register(StudentProfile)
admin.site.register(FeePayment)
admin.site.register(Complaints)
admin.site.register(Warden)
