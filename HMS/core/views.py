from django.shortcuts import render,redirect
from django.views.generic.edit import CreateView,FormView
from core.models import StudentProfile
from core.forms import StuentRegistrationForm,LoginForm
from django.urls import reverse_lazy
from django.contrib.auth import authenticate,login
from django.contrib.auth.models import User
from django.utils.crypto import get_random_string
# Create your views here.

class RegisterStudentView(CreateView):
    model = StudentProfile
    form_class = StuentRegistrationForm
    template_name = 'core/RegisterationForm.html'
    success_url = reverse_lazy('homeurl')

    def form_valid(self, form):
        student = form.save(commit=False)

        password = get_random_string(length=6)
        user = User.objects.create_user(
            username =student.usn,
            password=password,
            email=student.email,
            first_name = student.fname,
            last_name = student.lname
        )

        student.user = user
        student.save()
        print(f"Generated Password: {password}")
        return super().form_valid(form)
    

class LoginFormView(FormView):
    form_class = LoginForm
    template_name = 'core/LoginForm.html'
    success_url = reverse_lazy('homeurl')

    def form_valid(self, form):
        # Process form data
        username = form.cleaned_data['username']
        password = form.cleaned_data['password']

        # Authenticate User
        user = authenticate(self.request,username=username,password=password)

        if user is not None:
            login(self.request,user)

            if user.is_superuser:
                return redirect('/admin/')
            
            elif user.is_staff:
                return redirect('homeurl')
            
            else:
                return redirect('student_dashboard')
            
        else:
            # Failed Authentication

            form.add_error(None,"Please enter correct username and password")
            return self.form_invalid(form)
        
        
    def form_invalid(self, form):
      print("Form invalid:", form.errors)
      return super().form_invalid(form)

