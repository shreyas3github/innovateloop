from django.shortcuts import render
from rest_framework import generics, permissions, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from django.db.models import Q, Count
from .models import UserProfile, JobSeeker, Employer, Job, JobApplication, Message, UserAction
from .serializers import (
    UserSerializer, UserProfileSerializer, RegistrationSerializer,
    JobSeekerSerializer, EmployerSerializer,
    JobSerializer, JobCreateUpdateSerializer,
    JobApplicationSerializer, ApplyJobSerializer,
    MessageSerializer, SendMessageSerializer,
    UserActionSerializer, BlockUserSerializer
)


# ==================== AUTHENTICATION VIEWS ====================
class RegisterView(generics.CreateAPIView):
    """Register new users (Job Seeker, Employer, or Admin)"""
    serializer_class = RegistrationSerializer
    permission_classes = [permissions.AllowAny]
    
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        
        # Generate JWT tokens
        refresh = RefreshToken.for_user(user)
        
        return Response({
            'user': UserSerializer(user).data,
            'role': user.profile.role,
            'access': str(refresh.access_token),
            'refresh': str(refresh),
            'message': 'Registration successful'
        }, status=status.HTTP_201_CREATED)


class LoginView(APIView):
    """Login with username/password"""
    permission_classes = [permissions.AllowAny]
    
    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')
        
        if not username or not password:
            return Response({'error': 'Username and password are required'}, 
                          status=status.HTTP_400_BAD_REQUEST)
        
        user = authenticate(username=username, password=password)
        
        if user is None:
            return Response({'error': 'Invalid credentials'}, 
                          status=status.HTTP_401_UNAUTHORIZED)
        
        # Check if user is blocked
        try:
            if user.profile.is_blocked:
                return Response({
                    'error': 'Your account has been blocked',
                    'reason': user.profile.blocked_reason or 'No reason provided'
                }, status=status.HTTP_403_FORBIDDEN)
        except UserProfile.DoesNotExist:
            return Response({'error': 'User profile not found'}, 
                          status=status.HTTP_404_NOT_FOUND)
        
        # Generate JWT tokens
        refresh = RefreshToken.for_user(user)
        
        return Response({
            'user': UserSerializer(user).data,
            'role': user.profile.role,
            'access': str(refresh.access_token),
            'refresh': str(refresh),
            'message': 'Login successful'
        })


class CurrentUserView(APIView):
    """Get current authenticated user details"""
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        user = request.user
        profile = UserProfileSerializer(user.profile).data
        
        # Add role-specific data
        role_data = {}
        if user.profile.role == 'jobseeker':
            try:
                role_data = JobSeekerSerializer(user.jobseeker_profile).data
            except JobSeeker.DoesNotExist:
                pass
        elif user.profile.role == 'employer':
            try:
                role_data = EmployerSerializer(user.employer_profile).data
            except Employer.DoesNotExist:
                pass
        
        return Response({
            'user': UserSerializer(user).data,
            'profile': profile,
            'role_data': role_data
        })


# ==================== JOB VIEWS (PUBLIC) ====================
class JobListView(generics.ListAPIView):
    """List and search all jobs with filters"""
    serializer_class = JobSerializer
    permission_classes = [permissions.AllowAny]
    
    def get_queryset(self):
        queryset = Job.objects.all()
        
        # Search filters
        location = self.request.query_params.get('location')
        category = self.request.query_params.get('category')
        company = self.request.query_params.get('company')
        search = self.request.query_params.get('search')
        
        if location:
            queryset = queryset.filter(location__icontains=location)
        if category:
            queryset = queryset.filter(category__icontains=category)
        if company:
            queryset = queryset.filter(employer__company_name__icontains=company)
        if search:
            queryset = queryset.filter(
                Q(title__icontains=search) | 
                Q(description__icontains=search)
            )
        
        return queryset


class JobDetailView(generics.RetrieveAPIView):
    """Get detailed information about a specific job"""
    queryset = Job.objects.all()
    serializer_class = JobSerializer
    permission_classes = [permissions.AllowAny]


# ==================== JOB SEEKER VIEWS ====================
class JobSeekerProfileView(generics.RetrieveUpdateAPIView):
    """View and update JobSeeker profile"""
    serializer_class = JobSeekerSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_object(self):
        return self.request.user.jobseeker_profile


class ApplyJobView(APIView):
    """Apply for a job"""
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        serializer = ApplyJobSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        job_id = serializer.validated_data['job_id']
        job = Job.objects.get(id=job_id)
        
        # Check if user is a job seeker
        if request.user.profile.role != 'jobseeker':
            return Response({'error': 'Only job seekers can apply for jobs'}, 
                          status=status.HTTP_403_FORBIDDEN)
        
        # Check if already applied
        if JobApplication.objects.filter(job=job, applicant=request.user).exists():
            return Response({'error': 'You have already applied for this job'}, 
                          status=status.HTTP_400_BAD_REQUEST)
        
        # Get cover letter if provided
        cover_letter = request.data.get('cover_letter', '')
        
        application = JobApplication.objects.create(
            job=job,
            applicant=request.user,
            cover_letter=cover_letter
        )
        
        return Response({
            'message': 'Application submitted successfully',
            'application': JobApplicationSerializer(application).data
        }, status=status.HTTP_201_CREATED)


class MyApplicationsView(generics.ListAPIView):
    """List all applications submitted by the current job seeker"""
    serializer_class = JobApplicationSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return JobApplication.objects.filter(applicant=self.request.user)


# ==================== EMPLOYER VIEWS ====================
class EmployerProfileView(generics.RetrieveUpdateAPIView):
    """View and update Employer profile"""
    serializer_class = EmployerSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_object(self):
        return self.request.user.employer_profile


class JobCreateView(generics.CreateAPIView):
    """Create a new job posting"""
    serializer_class = JobCreateUpdateSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def perform_create(self, serializer):
        # Check if user is an employer
        if self.request.user.profile.role != 'employer':
            raise permissions.PermissionDenied('Only employers can post jobs')
        
        try:
            employer = self.request.user.employer_profile
        except Employer.DoesNotExist:
            raise permissions.PermissionDenied('Employer profile not found')
        
        serializer.save(employer=employer)


class EmployerJobsView(generics.ListAPIView):
    """List all jobs posted by the current employer"""
    serializer_class = JobSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        try:
            employer = self.request.user.employer_profile
            return Job.objects.filter(employer=employer)
        except Employer.DoesNotExist:
            return Job.objects.none()


class JobUpdateDeleteView(generics.RetrieveUpdateDestroyAPIView):
    """Update or delete a job posting"""
    serializer_class = JobCreateUpdateSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        try:
            employer = self.request.user.employer_profile
            return Job.objects.filter(employer=employer)
        except Employer.DoesNotExist:
            return Job.objects.none()


class JobApplicantsView(generics.ListAPIView):
    """View all applicants for a specific job"""
    serializer_class = JobApplicationSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        job_id = self.kwargs.get('job_id')
        
        # Verify the job belongs to the current employer
        try:
            employer = self.request.user.employer_profile
            job = Job.objects.get(id=job_id, employer=employer)
            return JobApplication.objects.filter(job=job)
        except (Employer.DoesNotExist, Job.DoesNotExist):
            return JobApplication.objects.none()


# ==================== MESSAGING VIEWS ====================
class SendMessageView(APIView):
    """Send a message to another user"""
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        serializer = SendMessageSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        recipient_id = serializer.validated_data['recipient_id']
        content = serializer.validated_data['content']
        job_application_id = serializer.validated_data.get('job_application_id')
        
        recipient = User.objects.get(id=recipient_id)
        job_application = None
        
        if job_application_id:
            try:
                job_application = JobApplication.objects.get(id=job_application_id)
            except JobApplication.DoesNotExist:
                pass
        
        message = Message.objects.create(
            sender=request.user,
            recipient=recipient,
            job_application=job_application,
            content=content
        )
        
        return Response({
            'message': 'Message sent successfully',
            'data': MessageSerializer(message).data
        }, status=status.HTTP_201_CREATED)


class MessagesView(generics.ListAPIView):
    """List all messages (sent and received)"""
    serializer_class = MessageSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        return Message.objects.filter(
            Q(sender=user) | Q(recipient=user)
        )


class ConversationView(APIView):
    """Get conversation with a specific user"""
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request, user_id):
        other_user = User.objects.get(id=user_id)
        messages = Message.objects.filter(
            Q(sender=request.user, recipient=other_user) |
            Q(sender=other_user, recipient=request.user)
        ).order_by('timestamp')
        
        # Mark messages as read
        Message.objects.filter(
            sender=other_user,
            recipient=request.user,
            is_read=False
        ).update(is_read=True)
        
        return Response(MessageSerializer(messages, many=True).data)


# ==================== ADMIN VIEWS ====================
class AdminDashboardView(APIView):
    """Admin dashboard with statistics"""
    permission_classes = [permissions.IsAdminUser]
    
    def get(self, request):
        stats = {
            'total_users': User.objects.count(),
            'total_jobseekers': UserProfile.objects.filter(role='jobseeker').count(),
            'total_employers': UserProfile.objects.filter(role='employer').count(),
            'total_jobs': Job.objects.count(),
            'total_applications': JobApplication.objects.count(),
            'blocked_users': UserProfile.objects.filter(is_blocked=True).count(),
        }
        
        return Response(stats)


class AllUsersView(generics.ListAPIView):
    """List all users with filtering"""
    serializer_class = UserProfileSerializer
    permission_classes = [permissions.IsAdminUser]
    
    def get_queryset(self):
        queryset = UserProfile.objects.all()
        
        role = self.request.query_params.get('role')
        is_blocked = self.request.query_params.get('is_blocked')
        
        if role:
            queryset = queryset.filter(role=role)
        if is_blocked is not None:
            queryset = queryset.filter(is_blocked=is_blocked.lower() == 'true')
        
        return queryset


class AllJobsView(generics.ListAPIView):
    """Admin view to manage all jobs"""
    queryset = Job.objects.all()
    serializer_class = JobSerializer
    permission_classes = [permissions.IsAdminUser]


class BlockUserView(APIView):
    """Block or unblock a user"""
    permission_classes = [permissions.IsAdminUser]
    
    def post(self, request):
        serializer = BlockUserSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        user_id = serializer.validated_data['user_id']
        reason = serializer.validated_data['reason']
        
        target_user = User.objects.get(id=user_id)
        profile = target_user.profile
        
        # Toggle block status
        is_blocking = not profile.is_blocked
        profile.is_blocked = is_blocking
        profile.blocked_reason = reason if is_blocking else None
        profile.save()
        
        # Log the action
        UserAction.objects.create(
            admin=request.user,
            target_user=target_user,
            action_type='blocked' if is_blocking else 'unblocked',
            reason=reason
        )
        
        return Response({
            'message': f"User {'blocked' if is_blocking else 'unblocked'} successfully",
            'is_blocked': is_blocking
        })


class UserActionsLogView(generics.ListAPIView):
    """View all admin action logs"""
    queryset = UserAction.objects.all()
    serializer_class = UserActionSerializer
    permission_classes = [permissions.IsAdminUser]


class DeleteJobView(APIView):
    """Admin delete any job"""
    permission_classes = [permissions.IsAdminUser]
    
    def delete(self, request, job_id):
        try:
            job = Job.objects.get(id=job_id)
            
            # Log the action
            UserAction.objects.create(
                admin=request.user,
                action_type='deleted_job',
                reason=f'Deleted job: {job.title}'
            )
            
            job.delete()
            
            return Response({'message': 'Job deleted successfully'})
        except Job.DoesNotExist:
            return Response({'error': 'Job not found'}, 
                          status=status.HTTP_404_NOT_FOUND)
