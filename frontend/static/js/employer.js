// Employer JavaScript

// Employer Dashboard
if (window.location.pathname.includes('/employer/dashboard')) {
    requireRole(['employer']);

    async function loadDashboard() {
        try {
            const response = await apiRequest('/api/employer/jobs/', 'GET');
            if (response) {
                const jobs = response;
                document.getElementById('totalJobs').textContent = jobs.length;

                // Calculate total applications
                const totalApps = jobs.reduce((sum, job) => sum + (job.applications_count || 0), 0);
                document.getElementById('totalApplications').textContent = totalApps;

                // Display recent jobs
                const recentDiv = document.getElementById('recentJobs');
                if (jobs.length === 0) {
                    recentDiv.innerHTML = '<p class="text-muted">No jobs posted yet. Create your first job posting!</p>';
                } else {
                    recentDiv.innerHTML = jobs.slice(0, 5).map(job => `
                        <div class="border-bottom py-3">
                            <div class="d-flex justify-content-between align-items-start">
                                <div>
                                    <h6>${job.title}</h6>
                                    <p class="text-muted mb-1">${job.location} • ${job.employment_type || 'N/A'}</p>
                                    <small class="text-muted">${job.applications_count || 0} applications</small>
                                </div>
                                <span class="badge badge-primary">${formatDate(job.created_at)}</span>
                            </div>
                        </div>
                    `).join('');
                }
            }
        } catch (error) {
            if (typeof toast !== 'undefined') {
                toast.show('Error loading dashboard', 'error');
            }
            console.error(error);
        }
    }

    loadDashboard();
}

// Post Job Form
if (document.getElementById('postJobForm')) {
    requireRole(['employer']);

    document.getElementById('postJobForm').addEventListener('submit', async function (e) {
        e.preventDefault();

        const submitText = document.getElementById('submitText');
        const submitSpinner = document.getElementById('submitSpinner');

        submitText.style.display = 'none';
        submitSpinner.style.display = 'inline-block';

        try {
            const formData = new FormData(this);
            const data = {};

            // Process form data
            for (let [key, value] of formData.entries()) {
                if (key === 'benefits') {
                    // Convert comma-separated string to array
                    data[key] = value ? value.split(',').map(b => b.trim()).filter(b => b) : [];
                } else if (key === 'is_featured' || key === 'is_active') {
                    // Convert checkboxes to boolean
                    data[key] = formData.get(key) === 'on';
                } else if (key === 'salary_min' || key === 'salary_max') {
                    // Convert to number if provided
                    data[key] = value ? parseFloat(value) : null;
                } else if (value) {
                    data[key] = value;
                }
            }

            // Ensure is_active is set
            if (!('is_active' in data)) {
                data.is_active = false;
            }
            if (!('is_featured' in data)) {
                data.is_featured = false;
            }

            console.log('Posting job with data:', data);

            const response = await apiRequest('/api/employer/jobs/create/', 'POST', data);

            if (response) {
                if (typeof toast !== 'undefined') {
                    toast.show('Job posted successfully!', 'success');
                } else {
                    alert('Job posted successfully!');
                }
                setTimeout(() => {
                    window.location.href = '/employer/dashboard';
                }, 1500);
            }
        } catch (error) {
            if (typeof toast !== 'undefined') {
                toast.show(error.message || 'Error posting job', 'error');
            } else {
                alert('Error posting job: ' + error.message);
            }
            console.error('Error posting job:', error);
        } finally {
            submitText.style.display = 'inline';
            submitSpinner.style.display = 'none';
        }
    });
}
