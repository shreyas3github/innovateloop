# Template views for serving HTML pages
from django.shortcuts import render

# Landing page
def index(request):
    return render(request, 'index.html')

# Auth pages
def register_page(request):
    return render(request, 'auth/register.html')

def login_page(request):
    return render(request, 'auth/login.html')

# Admin Auth pages
def admin_register_view(request):
    return render(request, 'admin/register.html')

def admin_login_view(request):
    return render(request, 'admin/login.html')

# ==================== ROLE-BASED HOME PAGES ====================
def jobseeker_home(request):
    return render(request, 'jobseeker/home.html')

def employer_home(request):
    return render(request, 'employer/home.html')

def admin_home(request):
    return render(request, 'admin/home.html')

# ==================== JOB SEEKER PAGES ====================
def jobseeker_dashboard(request):
    return render(request, 'jobseeker/dashboard.html')

def jobseeker_search(request):
    return render(request, 'jobseeker/search.html')

def jobseeker_applications(request):
    return render(request, 'jobseeker/applications.html')

def job_details(request):
    return render(request, 'jobseeker/job_details.html')

# ==================== EMPLOYER PAGES ====================
def employer_dashboard(request):
    return render(request, 'employer/dashboard.html')

def employer_post_job(request):
    return render(request, 'employer/post_job.html')

def employer_jobs(request):
    return render(request, 'employer/my_jobs.html')

def employer_applicants(request):
    return render(request, 'employer/applicants.html')

# ==================== ADMIN PAGES ====================
def admin_dashboard(request):
    return render(request, 'admin/dashboard.html')

def admin_users(request):
    return render(request, 'admin/users.html')

def admin_jobs(request):
    return render(request, 'admin/jobs.html')
