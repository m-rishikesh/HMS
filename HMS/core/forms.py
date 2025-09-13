from core.models import StudentProfile,Complaints,RoomChangeRequest
from django import forms

class StuentRegistrationForm(forms.ModelForm):
  class Meta:
    model = StudentProfile
    fields = ['fname','lname','usn','dob','gender','contact_no','email','address','course','room_preferences']  
    

class LoginForm(forms.Form):
  username = forms.CharField(required=True)
  password = forms.CharField(required=True)

class ComplaintsForm(forms.ModelForm):
  class Meta:
    model = Complaints
    fields = ['warden','subject','description']  

class RoomChangeForm(forms.ModelForm):
  class Meta:
    model = RoomChangeRequest
    fields = ['requested_room','reason']

class NotificationForm(forms.ModelForm):
  pass
    