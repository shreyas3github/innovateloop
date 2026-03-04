from django.contrib import admin
from .models import UserProfile, JobSeeker, Employer, Job, JobApplication, Message, UserAction


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'role', 'is_blocked', 'created_at']
    list_filter = ['role', 'is_blocked']
    search_fields = ['user__username', 'user__email']


@admin.register(JobSeeker)
class JobSeekerAdmin(admin.ModelAdmin):
    list_display = ['user', 'phone', 'experience']
    search_fields = ['user__username', 'skills']


@admin.register(Employer)
class EmployerAdmin(admin.ModelAdmin):
    list_display = ['company_name', 'industry', 'contact_email']
    search_fields = ['company_name', 'industry']


@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = ['title', 'employer', 'location', 'category', 'created_at']
    list_filter = ['category', 'location', 'created_at']
    search_fields = ['title', 'description', 'employer__company_name']


@admin.register(JobApplication)
class JobApplicationAdmin(admin.ModelAdmin):
    list_display = ['applicant', 'job', 'applied_at']
    list_filter = ['applied_at']
    search_fields = ['applicant__username', 'job__title']


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ['sender', 'recipient', 'timestamp', 'is_read']
    list_filter = ['is_read', 'timestamp']
    search_fields = ['sender__username', 'recipient__username', 'content']


@admin.register(UserAction)
class UserActionAdmin(admin.ModelAdmin):
    list_display = ['admin', 'target_user', 'action_type', 'timestamp']
    list_filter = ['action_type', 'timestamp']
    search_fields = ['admin__username', 'target_user__username', 'reason']

