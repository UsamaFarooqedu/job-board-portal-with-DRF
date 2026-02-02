from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import *
from .serializers import *
from .permissions import *
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import *

# API Views
class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.AllowAny]

class JobViewSet(viewsets.ModelViewSet):
    queryset = Job.objects.all()
    serializer_class = JobSerializer
    
    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsCompanyUser(), IsOwnerOrReadOnly()]
        elif self.action == 'apply':
            return [IsCandidateUser()]
        return [permissions.AllowAny()]

    def perform_create(self, serializer):
        serializer.save(company=self.request.user.company_profile)

    @action(detail=True, methods=['post'], permission_classes=[IsCandidateUser])
    def apply(self, request, pk=None):
        job = self.get_object()
        # Ensure candidate profile exists for the authenticated user
        try:
            candidate = request.user.candidate_profile
        except Candidate.DoesNotExist:
            candidate = Candidate.objects.create(user=request.user)

        if Application.objects.filter(job=job, candidate=candidate).exists():
            return Response({"detail": "Already applied."}, status=status.HTTP_400_BAD_REQUEST)
        
        serializer = ApplicationSerializer(data=request.data)
        if serializer.is_valid():
            application = serializer.save(job=job, candidate=candidate)
            return Response(ApplicationSerializer(application).data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class ApplicationViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = ApplicationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.is_company:
            return Application.objects.filter(job__company=user.company_profile)
        elif user.is_candidate:
            return Application.objects.filter(candidate=user.candidate_profile)
        return Application.objects.none()

# Frontend Views

def home(request):
    jobs = Job.objects.filter(is_active=True)
    return render(request, 'app1/home.html', {'jobs': jobs})

def register_view(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
    else:
        form = UserRegistrationForm()
    return render(request, 'app1/register.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        form = LoginForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('home')
    else:
        form = LoginForm()
    return render(request, 'app1/login.html', {'form': form})

def logout_view(request):
    logout(request)
    return redirect('home')

@login_required
def job_create(request):
    if not request.user.is_company:
        return redirect('home')
    
    if request.method == 'POST':
        form = JobForm(request.POST)
        if form.is_valid():
            job = form.save(commit=False)
            job.company = request.user.company_profile
            job.save()
            return redirect('home')
    else:
        form = JobForm()
    return render(request, 'app1/job_form.html', {'form': form})

@login_required
def job_detail(request, pk):
    job = get_object_or_404(Job, pk=pk)
    has_applied = False
    candidate = None

    if request.user.is_candidate:
        candidate, created = Candidate.objects.get_or_create(
            user=request.user
        )

        has_applied = Application.objects.filter(
            job=job,
            candidate=candidate
        ).exists()

    if request.method == 'POST' and request.user.is_candidate:
        if has_applied:
            messages.error(request, "You have already applied.")
        else:
            form = ApplicationForm(request.POST, request.FILES)
            if form.is_valid():
                application = form.save(commit=False)
                application.job = job
                application.candidate = candidate
                application.save()
                messages.success(request, "Applied successfully!")
                return redirect('job_detail', pk=pk)
    else:
        form = ApplicationForm()

    return render(request, 'app1/job_detail.html', {
        'job': job,
        'form': form,
        'has_applied': has_applied
    })

@login_required
def dashboard(request):
    if request.user.is_company:
        jobs = Job.objects.filter(company=request.user.company_profile)
        applications = Application.objects.filter(job__company=request.user.company_profile)
        return render(request, 'app1/dashboard_company.html', {'jobs': jobs, 'applications': applications})
    elif request.user.is_candidate:
        candidate, created = Candidate.objects.get_or_create(
            user=request.user
        )

        applications = Application.objects.filter(candidate=candidate)

        if request.method == 'POST':
            profile_form = CandidateProfileForm(
                request.POST,
                request.FILES,
                instance=candidate
            )
            if profile_form.is_valid():
                profile_form.save()
                messages.success(request, 'Profile updated successfully!')
                return redirect('dashboard')
        else:
            profile_form = CandidateProfileForm(instance=candidate)

        return render(request, 'app1/dashboard_candidate.html', {
            'applications': applications,
            'profile_form': profile_form
        })
    else:
        return redirect('home')
    