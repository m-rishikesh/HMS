from django.db import models
from django.contrib.auth.models import AbstractUser,User
from datetime import date
from django.utils import timezone
from django.db.models.signals import post_save
from django.dispatch import receiver
# Create your models here.

# class User(AbstractUser):
#     pass

class Room(models.Model):
    ROOM_TYPES = (
        ('double','Double'),
        ('triple','Triple')
    )
    room_no = models.PositiveIntegerField(unique=True)
    room_type = models.CharField(choices=ROOM_TYPES,max_length=10 )
    capacity = models.PositiveIntegerField()

    def __str__(self):
        room_type = self.room_type.upper()
        return f"Room: {self.room_no} ( {room_type} ) "

class GenderChoice(models.TextChoices):
    MALE = 'M','Male',
    FEMALE = 'F','Female'

class CourseChoice(models.TextChoices):
    CSE = 'CSE','CSE',
    ISE = 'ISE','ISE'

class RoomPreference(models.TextChoices):
    DOUBLE = 'double','Double',
    TRIPLE = 'triple','Triple'
    

class StudentProfile(models.Model):
    fname = models.CharField(max_length=50,null=False)
    lname = models.CharField(max_length=50,null=False)
    usn = models.CharField(max_length=50,null=False,primary_key=True)
    dob = models.DateField(auto_now=False, auto_now_add=False)
    gender = models.CharField(max_length=50,choices=GenderChoice.choices)
    contact_no = models.CharField(max_length=10,null=False)
    email = models.EmailField(max_length=254,null=False)
    address = models.TextField()
    created_at = models.DateField(auto_now_add=True)
    course = models.CharField(null=True,choices=CourseChoice.choices)
    user = models.OneToOneField(User,on_delete=models.CASCADE,related_name='studentuser')
    alloted_room = models.ForeignKey(Room,on_delete=models.SET_NULL,null=True,blank=True,related_name='std_room')
    room_preferences = models.CharField(choices=RoomPreference.choices,max_length=10)

    def __str__(self):
        return f'{self.fname} - {self.usn}'

class FeePayment(models.Model):
    student = models.ForeignKey(StudentProfile,on_delete=models.CASCADE,related_name='fees')
    academic_year = models.PositiveIntegerField()
    amount = models.CharField(max_length=50)
    is_paid = models.BooleanField(default=False)
    paid_on = models.DateTimeField(null=True,blank=True)

    class Meta:
        unique_together = ('student','academic_year')
    
    def __str__(self):
        return f"{self.student} - {self.academic_year}"

# Signal below models
@receiver(post_save, sender=StudentProfile)
def create_fee_records(sender, instance, created, **kwargs):
    if created:
        current_year = date.today().year
        for i in range(4):
            FeePayment.objects.get_or_create(
                student=instance,
                academic_year=current_year + i,
                defaults={'amount': 10000.00}
            )

class Warden(models.Model):
    user = models.OneToOneField(User,limit_choices_to={'is_staff':True,'is_superuser':False}, on_delete=models.CASCADE,related_name='warden')


    def __str__(self):
        return self.user.username

class Complaints(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE,related_name='complaints_stud',limit_choices_to={'is_staff':False,'is_superuser':False})
    warden = models.ForeignKey(Warden, on_delete=models.CASCADE, related_name='complaints_ward')
    description = models.TextField()
    subject = models.CharField(max_length=50)
    submitted_on = models.DateTimeField(auto_now_add=True)
    resolved_on = models.DateTimeField(null=True, blank=True)
    resolved_by_warden = models.BooleanField(default=False)
    resolved_by_student = models.BooleanField(default=False)
    status = models.CharField(
        max_length=50,
        choices=[('pending','Pending'),('resolved','Resolved')],
        default='pending'
        )

    def save(self,*args,**kwargs):
        if self.resolved_by_student and self.resolved_by_warden:
            self.status = 'resolved'
            self.resolved_on = timezone.now()
        else:
            self.status = 'pending'
        
        super().save(*args,**kwargs)

    def __str__(self):
        return f"{self.subject} ({self.status}) X {self.student}"


class RoomChangeRequest(models.Model):
    STATUS_CHOICE = (
        ('pending','Pending'),
        ('approved','Approved'),
        ('rejected','Rejected')
    )
    student = models.ForeignKey(StudentProfile, related_name='std_room_change', on_delete=models.CASCADE)
    warden = models.ForeignKey(Warden, related_name='std_room_change', on_delete=models.CASCADE)
    requested_room = models.ForeignKey(Room, related_name='requested_room', on_delete=models.CASCADE)
    reason = models.TextField()
    status = models.CharField(choices=STATUS_CHOICE, max_length=50,default='pending')
    requested_on = models.DateField( auto_now_add=True)
    decided_on = models.DateTimeField(null=True,blank=True)

    def __str__(self):
        return f"{self.student.fname} - Room Change"

    def approve(self):
        if self.requested_room and self.requested_room.capacity > self.requested_room.std_room.count():
            self.student.alloted_room = self.requested_room
            self.student.save()
            self.status='approved'
            self.decided_on = timezone.now()
            self.save()
        else:
            raise ValueError("Requested Room is Full or invalid")
        
    def reject(self):
        self.status = 'rejected'
        self.decided_on = timezone.now()
        self.save()


class Notification(models.Model):
    description = models.TextField()
    subject = models.CharField(max_length=50)
    published_at = models.DateField(auto_now_add=True)
    published_by = models.ForeignKey(User, on_delete=models.CASCADE,related_name='published_notifications')

    def __str__(self):
        return self.subject