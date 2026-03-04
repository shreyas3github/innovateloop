# Frontend URLs - All template/page views
from django.urls import path
from . import template_views

urlpatterns = [
    # ==================== HOME ====================
    path('', template_views.index, name='index'),
    
    # ==================== AUTHENTICATION PAGES ====================
    path('auth/register', template_views.register_page, name='register-page'),
    path('auth/login', template_views.login_page, name='login-page'),
    
    # Admin Authorization
    path('admin/register', template_views.admin_register_view, name='admin_register'),
    path('admin/login', template_views.admin_login_view, name='admin_login'),
    
    # ==================== ROLE-BASED HOME PAGES ====================
    path('jobseeker/home', template_views.jobseeker_home, name='jobseeker-home'),
    path('employer/home', template_views.employer_home, name='employer-home'),
    path('admin/home', template_views.admin_home, name='admin-home-page'),
    
    # ==================== JOB SEEKER PAGES ====================
    path('jobseeker/dashboard', template_views.jobseeker_dashboard, name='jobseeker-dashboard'),
    path('jobseeker/search', template_views.jobseeker_search, name='jobseeker-search'),
    path('jobseeker/applications', template_views.jobseeker_applications, name='jobseeker-applications'),
    path('job/details', template_views.job_details, name='job-details'),
    
    # ==================== EMPLOYER PAGES ====================
    path('employer/dashboard', template_views.employer_dashboard, name='employer-dashboard'),
    path('employer/post-job', template_views.employer_post_job, name='employer-post-job'),
    path('employer/jobs', template_views.employer_jobs, name='employer-jobs'),
    path('employer/applicants', template_views.employer_applicants, name='employer-applicants'),
    
    # ==================== ADMIN PAGES ====================
    path('admin/dashboard', template_views.admin_dashboard, name='admin-dashboard-page'),
    path('admin/users', template_views.admin_users, name='admin-users-page'),
    path('admin/jobs', template_views.admin_jobs, name='admin-jobs-page'),
]
