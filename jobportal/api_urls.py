# API URLs - All backend API endpoints
from django.urls import path
from .views import (
    # Authentication
    RegisterView, LoginView, CurrentUserView,
    
    # Public Job Views
    JobListView, JobDetailView,
    
    # Job Seeker Views
    JobSeekerProfileView, ApplyJobView, MyApplicationsView,
    
    # Employer Views
    EmployerProfileView, JobCreateView, EmployerJobsView,
    JobUpdateDeleteView, JobApplicantsView,
    
    # Messaging
    SendMessageView, MessagesView, ConversationView,
    
    # Admin Views
    AdminDashboardView, AllUsersView, AllJobsView,
    BlockUserView, UserActionsLogView, DeleteJobView
)

urlpatterns = [
    # ==================== AUTHENTICATION ====================
    path('auth/register/', RegisterView.as_view(), name='api-register'),
    path('auth/login/', LoginView.as_view(), name='api-login'),
    path('auth/me/', CurrentUserView.as_view(), name='api-current-user'),
    
    # ==================== PUBLIC JOB VIEWS ====================
    path('jobs/', JobListView.as_view(), name='api-job-list'),
    path('jobs/<int:pk>/', JobDetailView.as_view(), name='api-job-detail'),
    
    # ==================== JOB SEEKER ====================
    path('jobseeker/profile/', JobSeekerProfileView.as_view(), name='api-jobseeker-profile'),
    path('jobseeker/apply/', ApplyJobView.as_view(), name='api-apply-job'),
    path('jobseeker/applications/', MyApplicationsView.as_view(), name='api-my-applications'),
    
    # ==================== EMPLOYER ====================
    path('employer/profile/', EmployerProfileView.as_view(), name='api-employer-profile'),
    path('employer/jobs/', EmployerJobsView.as_view(), name='api-employer-jobs'),
    path('employer/jobs/create/', JobCreateView.as_view(), name='api-job-create'),
    path('employer/jobs/<int:pk>/', JobUpdateDeleteView.as_view(), name='api-job-update-delete'),
    path('employer/jobs/<int:job_id>/applicants/', JobApplicantsView.as_view(), name='api-job-applicants'),
    
    # ==================== MESSAGING ====================
    path('messages/', MessagesView.as_view(), name='api-messages'),
    path('messages/send/', SendMessageView.as_view(), name='api-send-message'),
    path('messages/conversation/<int:user_id>/', ConversationView.as_view(), name='api-conversation'),
    
    # ==================== ADMIN ====================
    path('admin/dashboard/', AdminDashboardView.as_view(), name='api-admin-dashboard'),
    path('admin/users/', AllUsersView.as_view(), name='api-admin-users'),
    path('admin/jobs/', AllJobsView.as_view(), name='api-admin-jobs'),
    path('admin/jobs/<int:job_id>/delete/', DeleteJobView.as_view(), name='api-admin-delete-job'),
    path('admin/users/block/', BlockUserView.as_view(), name='api-block-user'),
    path('admin/actions/', UserActionsLogView.as_view(), name='api-admin-actions'),
]
