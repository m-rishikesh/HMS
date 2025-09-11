from django.db import models
from django.contrib.auth.models import AbstractUser,User
# Create your models here.

# class User(AbstractUser):
#     pass

class GenderChoice(models.TextChoices):
    MALE = 'M','Male',
    FEMALE = 'F','Female'

class CourseChoice(models.TextChoices):
    CSE = 'CSE','CSE',
    ISE = 'ISE','ISE'
    

class StudentProfile(models.Model):
    fname = models.CharField(max_length=50,null=False)
    lname = models.CharField(max_length=50,null=False)
    usn = models.CharField(max_length=50,null=False,primary_key=True)
    dob = models.DateField(auto_now=False, auto_now_add=False)
    gender = models.CharField(max_length=50,choices=GenderChoice.choices)
    contact_no = models.CharField(max_length=10,null=False)
    email = models.EmailField(max_length=254,null=False)
    address = models.TextField()
    course = models.CharField(null=True,choices=CourseChoice.choices)
    user = models.ForeignKey(User,on_delete=models.CASCADE)

    def __str__(self):
        return f'{self.fname} - {self.usn}'

class Payment(models.Model):
    pass





