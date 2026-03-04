from rest_framework import serializers
from django.contrib.auth.models import User
from .models import (
    UserProfile, JobSeeker, Employer, Job, JobApplication, 
    Message, UserAction, JobCategory, Skill, SavedJob, Notification
)


# ==================== USER SERIALIZERS ====================
class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name']


class UserProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = UserProfile
        fields = '__all__'


class RegistrationSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=150)
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, min_length=6)
    first_name = serializers.CharField(max_length=150, required=False, allow_blank=True)
    last_name = serializers.CharField(max_length=150, required=False, allow_blank=True)
    role = serializers.ChoiceField(choices=['jobseeker', 'employer', 'admin'])
    
    # JobSeeker fields
    phone = serializers.CharField(max_length=15, required=False, allow_blank=True)
    skills = serializers.CharField(required=False, allow_blank=True)
    experience = serializers.CharField(max_length=50, required=False, allow_blank=True)
    resume = serializers.FileField(required=False, allow_null=True)
    
    # Employer fields
    company_name = serializers.CharField(max_length=200, required=False, allow_blank=True)
    company_description = serializers.CharField(required=False, allow_blank=True)
    industry = serializers.CharField(max_length=100, required=False, allow_blank=True)
    website = serializers.URLField(required=False, allow_blank=True)
    contact_email = serializers.EmailField(required=False, allow_blank=True)
    employer_phone = serializers.CharField(max_length=15, required=False, allow_blank=True)
    
    def validate(self, data):
        role = data.get('role')
        
        # Validate role-specific required fields
        if role == 'employer' and not data.get('company_name'):
            raise serializers.ValidationError({"company_name": "Company name is required for employers"})
        
        # Check if username already exists
        if User.objects.filter(username=data['username']).exists():
            raise serializers.ValidationError({"username": "Username already exists"})
        
        # Check if email already exists
        if User.objects.filter(email=data['email']).exists():
            raise serializers.ValidationError({"email": "Email already exists"})
        
        return data
    
    def create(self, validated_data):
        # Extract role-specific data
        role = validated_data.pop('role')
        phone = validated_data.pop('phone', '')
        skills = validated_data.pop('skills', '')  # Will be ignored for now
        experience = validated_data.pop('experience', '')
        resume = validated_data.pop('resume', None)
        company_name = validated_data.pop('company_name', '')
        company_description = validated_data.pop('company_description', '')
        industry = validated_data.pop('industry', '')
        website = validated_data.pop('website', '')
        contact_email = validated_data.pop('contact_email', '')
        employer_phone = validated_data.pop('employer_phone', '')
        
        # Create user
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password=validated_data['password'],
            first_name=validated_data.get('first_name', ''),
            last_name=validated_data.get('last_name', '')
        )
        
        # Make admin users superuser
        if role == 'admin':
            user.is_staff = True
            user.is_superuser = True
            user.save()
        
        # Create user profile
        UserProfile.objects.create(user=user, role=role)
        
        # Create role-specific profile
        if role == 'jobseeker':
            JobSeeker.objects.create(
                user=user,
                phone=phone,
                experience=experience,
                resume=resume
                # skills will be added separately via profile update
            )
        elif role == 'employer':
            Employer.objects.create(
                user=user,
                company_name=company_name,
                company_description=company_description,
                industry=industry,
                website=website,
                contact_email=contact_email,
                phone=employer_phone
            )
        
        return user


# ==================== PROFILE SERIALIZERS ====================
class JobSeekerSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = JobSeeker
        fields = '__all__'


class EmployerSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = Employer
        fields = '__all__'


# ==================== JOB SERIALIZERS ====================
class JobSerializer(serializers.ModelSerializer):
    employer = EmployerSerializer(read_only=True)
    applications_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Job
        fields = '__all__'
    
    def get_applications_count(self, obj):
        return obj.applications.count()


class JobCreateUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Job
        fields = [
            'title', 'description', 'requirements', 'responsibilities',
            'salary_min', 'salary_max', 'salary_display', 'location',
            'category', 'employment_type', 'experience_level', 'remote_option',
            'benefits', 'application_deadline', 'is_featured', 'is_active'
        ]


# ==================== APPLICATION SERIALIZERS ====================
class JobApplicationSerializer(serializers.ModelSerializer):
    applicant = UserSerializer(read_only=True)
    job = JobSerializer(read_only=True)
    
    class Meta:
        model = JobApplication
        fields = '__all__'


class ApplyJobSerializer(serializers.Serializer):
    job_id = serializers.IntegerField()
    
    def validate_job_id(self, value):
        if not Job.objects.filter(id=value).exists():
            raise serializers.ValidationError("Job does not exist")
        return value


# ==================== MESSAGE SERIALIZERS ====================
class MessageSerializer(serializers.ModelSerializer):
    sender = UserSerializer(read_only=True)
    recipient = UserSerializer(read_only=True)
    
    class Meta:
        model = Message
        fields = '__all__'


class SendMessageSerializer(serializers.Serializer):
    recipient_id = serializers.IntegerField()
    job_application_id = serializers.IntegerField(required=False, allow_null=True)
    content = serializers.CharField()
    
    def validate_recipient_id(self, value):
        if not User.objects.filter(id=value).exists():
            raise serializers.ValidationError("Recipient does not exist")
        return value


# ==================== ADMIN SERIALIZERS ====================
class UserActionSerializer(serializers.ModelSerializer):
    admin = UserSerializer(read_only=True)
    target_user = UserSerializer(read_only=True)
    
    class Meta:
        model = UserAction
        fields = '__all__'


class BlockUserSerializer(serializers.Serializer):
    user_id = serializers.IntegerField()
    reason = serializers.CharField()
    
    def validate_user_id(self, value):
        if not User.objects.filter(id=value).exists():
            raise serializers.ValidationError("User does not exist")
        return value

