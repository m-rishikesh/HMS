from django.shortcuts import render,redirect,get_object_or_404
from django.views.generic.edit import CreateView,FormView
from django.views.generic import DetailView,TemplateView,ListView
from django.views import View
from core.models import StudentProfile,FeePayment,Complaints,Warden,Room,RoomChangeRequest,Notification
from core.forms import StuentRegistrationForm,LoginForm,ComplaintsForm,RoomChangeForm
from django.urls import reverse_lazy
from django.contrib.auth import authenticate,login
from django.contrib.auth.models import User
from django.utils.crypto import get_random_string
from django.http import Http404,HttpResponse
from django.utils import timezone
from django.contrib.auth.mixins import LoginRequiredMixin,UserPassesTestMixin

# ******************* STUDENT's Views ************************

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
                return redirect('warden_dashboard')
            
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
        return fees
    

    
class StudentFeePaymentView(LoginRequiredMixin,View):
    def post(self,request):
        student = get_object_or_404(StudentProfile,user = self.request.user)
        academic_year = request.POST.get("academic_year")
        fees_payment = get_object_or_404(FeePayment,academic_year=academic_year,student=student)
        if fees_payment and not fees_payment.is_paid:
            fees_payment.is_paid = True
            fees_payment.paid_on = timezone.now()
            fees_payment.save() 
        if fees_payment.is_paid and not student.alloted_room and student.created_at.year == fees_payment.academic_year:
            room = self.allocate_room(student.room_preferences)
            if room:
                student.alloted_room = room
                student.save()
            else:
                return HttpResponse('Room Not Allocated',status=400)
        return redirect('fee_details')
    def allocate_room(self,room_preferences):
            room_list = Room.objects.filter(room_type=room_preferences)
            for room in room_list:
                if room.capacity > room.std_room.count():
                    return room
            return None
        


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

class RoomChangeRequestView(LoginRequiredMixin,CreateView):
    model = RoomChangeRequest
    form_class = RoomChangeForm
    template_name = 'core/room_change.html'
    success_url = reverse_lazy('student_dashboard')

    def form_valid(self, form):
        form.instance.student = self.request.user.studentuser
        form.instance.warden = Warden.objects.first()
        form.instance.status = 'pending'
        return super().form_valid(form)
    
class ListNotification(LoginRequiredMixin,ListView):
    model = Notification
    template_name = 'core/list_notification.html'
    context_object_name = 'notifications'

    def get_queryset(self):
        return Notification.objects.all().order_by('-published_at')[:10]
    

# ******************* WARDEN's Views ************************

class WardenDashboardView(LoginRequiredMixin, TemplateView):
    template_name = 'core/Warden_dashboard.html'
    login_url = 'homeurl' 

class RoomChangeRequestWardenView(LoginRequiredMixin,ListView):
    model = Warden
    template_name = 'core/warden_roomchange_request.html'
    context_object_name = 'roomsrequest'

    def get_queryset(self):
        warden_profile = Warden.objects.first()
        room_request = warden_profile.std_room_change.filter(status='pending')
        return room_request
    
class ResolvedRoomChangeRequest(LoginRequiredMixin,View):
    def post(self, request, pk):
        complaint = get_object_or_404(RoomChangeRequest, pk=pk, warden__user=request.user)
        complaint.status = 'approved'
        complaint.decided_on = timezone.now()
        no_of_students = StudentProfile.objects.filter(alloted_room=complaint.requested_room).count()
        if no_of_students < complaint.requested_room.capacity:
            complaint.student.alloted_room = complaint.requested_room
            complaint.student.save()
        else:
            return render(request, "core/room_change_error.html", {"error_message": "No Vacant Seats Available in that Room"})

        complaint.save()
        return redirect('change_room')

class RejectedRoomChangeRequest(LoginRequiredMixin,View):
    def post(self, request, pk):
        complaint = get_object_or_404(RoomChangeRequest, pk=pk, warden__user=request.user)
        complaint.status = 'rejected'
        complaint.decided_on = timezone.now()
        complaint.save()  
        return redirect('change_room')

class StudentListWardenView(LoginRequiredMixin,ListView):
    model = StudentProfile
    template_name = 'core/studentlistwarden.html'
    context_object_name = 'students'

class StudentDetailWardenView(LoginRequiredMixin,DetailView):
    model = StudentProfile
    template_name = 'core/student_detail_warden.html'
    context_object_name = 'student'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        student = self.get_object()
        context['fees'] = FeePayment.objects.filter(student=student)
        return context


class NotificationCreateView(LoginRequiredMixin,UserPassesTestMixin,CreateView):
    model = Notification
    fields = ['subject','description']
    template_name = 'core/create_notification.html'
    context_object_name = 'notification_data'
    success_url = '/warden_dashboard/'

    def form_valid(self, form):
        form.instance.published_by = self.request.user
        return super().form_valid(form)
    
    def test_func(self):
        return self.request.user.is_staff or self.request.user.is_superuser
    
class ComplaintWardenView(LoginRequiredMixin,ListView):
    model = Complaints
    template_name = 'core/list_complaint_warden.html'
    context_object_name = 'complaints'

    def get_queryset(self):
        return Complaints.objects.all().order_by('-submitted_on')
    
class ResolvedComplaintWardenView(LoginRequiredMixin,UserPassesTestMixin,View):
    def post(self,request,pk):
        complaint = get_object_or_404(Complaints,pk=pk)
        complaint.resolved_by_warden = True
        complaint.save()
        return redirect('list_complaint')
    
    def test_func(self):
        
        return self.request.user.is_staff or self.request.user.is_superuser



