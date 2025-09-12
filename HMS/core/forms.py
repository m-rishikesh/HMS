from core.models import StudentProfile,Complaints
from django import forms

class StuentRegistrationForm(forms.ModelForm):
  class Meta:
    model = StudentProfile
    fields = ['fname','lname','usn','dob','gender','contact_no','email','address','course']  
    

class LoginForm(forms.Form):
  username = forms.CharField(required=True)
  password = forms.CharField(required=True)

class ComplaintsForm(forms.ModelForm):
  class Meta:
    model = Complaints
    fields = ['warden','subject','description']  
    