from django.shortcuts import render,redirect,get_object_or_404
from django.views.generic.edit import CreateView,FormView
from django.views.generic import DetailView,TemplateView,ListView
from django.views import View
from core.models import StudentProfile,FeePayment,Complaints,Warden
from core.forms import StuentRegistrationForm,LoginForm,ComplaintsForm
from django.urls import reverse_lazy
from django.contrib.auth import authenticate,login
from django.contrib.auth.models import User
from django.utils.crypto import get_random_string
from django.http import Http404

from django.contrib.auth.mixins import LoginRequiredMixin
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
    
class StudentDashboardView(LoginRequiredMixin, TemplateView):
    template_name = 'core/Student_dashboard.html'
    login_url = 'homeurl'         

class StudentDetailView(LoginRequiredMixin,DetailView):
    model = StudentProfile
    template_name = 'core/StudentProfile.html'
    context_object_name = 'StudentDetail'

    def get_object(self):
        print("user: ",self.request.user)
        return StudentProfile.objects.get(user=self.request.user)

class StudentFeeDetails(LoginRequiredMixin,ListView):
    model = FeePayment
    template_name = 'core/fee_detail.html'
    context_object_name = 'fees'

    def get_queryset(self):
        fees = FeePayment.objects.filter(student__user = self.request.user).order_by('academic_year')
        print(fees)
        return fees

class ReceiptView(LoginRequiredMixin,DetailView):
    model = FeePayment
    template_name = 'core/receipt.html'
    context_object_name = 'fee'

    def get_object(self,queryset=None):
        fee = super().get_object(queryset)

        if fee.student.user != self.request.user:
            raise Http404('You are not allowed to view this receipt.')
        if fee.is_paid != True:
            raise Http404('Receipt is only available for paid fees.')
        
        return fee
    
class ComplaintsView(LoginRequiredMixin,CreateView):
    model = Complaints
    template_name = 'core/complaints.html'
    form_class = ComplaintsForm
    success_url = reverse_lazy('complaints_std')

    def form_valid(self, form):
        form.instance.student = self.request.user
        return super().form_valid(form)
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['wardens'] = Warden.objects.all()  # pass wardens to template
        context['complaints'] = Complaints.objects.filter(student=self.request.user)
        return context
    
class ResolveComplaintView(LoginRequiredMixin, View):
    def post(self, request, pk):
        complaint = get_object_or_404(Complaints, pk=pk, student=request.user)
        complaint.resolved_by_student = True
        complaint.save()  
        return redirect('complaints_std')
    
class UnResolveComplaintView(LoginRequiredMixin, View):
    def post(self, request, pk):
        complaint = get_object_or_404(Complaints, pk=pk, student=request.user)
        complaint.resolved_by_student = False
        complaint.save()  
        return redirect('complaints_std')
