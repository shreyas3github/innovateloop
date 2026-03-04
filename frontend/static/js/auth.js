// ==================== REGISTER FORM ====================

if (document.getElementById('registerForm')) {
    const roleSelect = document.getElementById('role');
    const jobseekerFields = document.getElementById('jobseekerFields');
    const employerFields = document.getElementById('employerFields');

    // Show/hide role-specific fields
    roleSelect.addEventListener('change', function () {
        const role = this.value;
        jobseekerFields.style.display = role === 'jobseeker' ? 'block' : 'none';
        employerFields.style.display = role === 'employer' ? 'block' : 'none';

        const companyName = document.getElementById('company_name');
        if (role === 'employer') {
            companyName.setAttribute('required', 'required');
        } else {
            companyName.removeAttribute('required');
        }
    });

    // Pre-select role from URL parameter (?role=jobseeker)
    const urlParams = new URLSearchParams(window.location.search);
    const roleParam = urlParams.get('role');
    if (roleParam) {
        roleSelect.value = roleParam;
        roleSelect.dispatchEvent(new Event('change'));
    }

    // Handle form submission
    document.getElementById('registerForm').addEventListener('submit', async function (e) {
        e.preventDefault();

        const submitText = document.getElementById('submitText');
        const submitSpinner = document.getElementById('submitSpinner');
        const submitBtn = this.querySelector('button[type="submit"]');

        // Disable button to prevent double-submit
        submitBtn.disabled = true;
        submitText.style.display = 'none';
        submitSpinner.style.display = 'inline-block';

        try {
            const formData = new FormData(this);
            const resume = formData.get('resume');

            // Build data object — include ALL fields, even empty ones for required fields
            const data = {};
            formData.forEach((value, key) => {
                if (key !== 'resume') {
                    data[key] = value;
                }
            });

            // Validate required fields before sending
            if (!data.role) {
                showAlert('Please select a role (Job Seeker or Employer).', 'danger');
                return;
            }
            if (!data.username || !data.email || !data.password) {
                showAlert('Please fill in username, email, and password.', 'danger');
                return;
            }

            let response;

            // If resume is present, use multipart/form-data
            if (resume && resume.size > 0) {
                response = await apiRequestWithFile('/auth/register/', formData);
            } else {
                // Use JSON
                response = await fetch(`${API_BASE}/api/auth/register/`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(data)
                });
            }

            const result = await response.json();

            if (response.ok) {
                // Registration successful — redirect to login page
                showAlert('Account created successfully! Redirecting to login...', 'success');
                setTimeout(() => {
                    window.location.href = '/auth/login';
                }, 1500);
            } else {
                // Show validation errors
                let errorMessage = 'Registration failed. ';
                if (typeof result === 'object') {
                    for (const key of Object.keys(result)) {
                        const val = result[key];
                        if (Array.isArray(val)) {
                            errorMessage += val[0] + ' ';
                        } else if (typeof val === 'string') {
                            errorMessage += val + ' ';
                        }
                    }
                }
                showAlert(errorMessage.trim() || 'Please check your inputs.', 'danger');
            }
        } catch (error) {
            console.error('Registration error:', error);
            showAlert('An error occurred. Please try again.', 'danger');
        } finally {
            submitBtn.disabled = false;
            submitText.style.display = 'inline';
            submitSpinner.style.display = 'none';
        }
    });
}


// ==================== LOGIN FORM ====================

if (document.getElementById('loginForm')) {
    document.getElementById('loginForm').addEventListener('submit', async function (e) {
        e.preventDefault();

        const submitText = document.getElementById('submitText');
        const submitSpinner = document.getElementById('submitSpinner');
        const submitBtn = this.querySelector('button[type="submit"]');

        submitBtn.disabled = true;
        submitText.style.display = 'none';
        submitSpinner.style.display = 'inline-block';

        try {
            const formData = new FormData(this);
            const data = Object.fromEntries(formData);

            const response = await fetch(`${API_BASE}/api/auth/login/`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(data)
            });

            const result = await response.json();

            if (response.ok) {
                // Save auth data
                setAuthToken(result.access, result.refresh);
                setUserData(result.user, result.role);

                showAlert('Login successful! Redirecting...', 'success');

                // Redirect to role-specific home page
                setTimeout(() => {
                    redirectToDashboard();
                }, 1000);
            } else {
                showAlert(result.error || result.detail || 'Login failed. Please check your credentials.', 'danger');
            }
        } catch (error) {
            console.error('Login error:', error);
            showAlert('An error occurred. Please try again.', 'danger');
        } finally {
            submitBtn.disabled = false;
            submitText.style.display = 'inline';
            submitSpinner.style.display = 'none';
        }
    });
}
