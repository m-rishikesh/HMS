from core.models import StudentProfile
from django import forms

class StuentRegistrationForm(forms.ModelForm):
  class Meta:
    model = StudentProfile
    fields = ['fname','lname','usn','dob','gender','contact_no','email','address','course']  
    labels = {
      'fname':'First Name',
      'lname': 'Last Name',
      'usn' : 'USN',
      'dob' : 'Date Of Birth',
      'gender' : 'Gender',
      'contact_no' : 'Phone No',
      'email' : 'Email',
      'address' : 'Address',
      'course' : 'Course'
    }

class LoginForm(forms.Form):
  username = forms.CharField(required=True)
  password = forms.CharField(required=True)