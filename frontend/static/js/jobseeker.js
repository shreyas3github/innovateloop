// Job Seeker JavaScript

// Load job seeker dashboard
if (window.location.pathname.includes('/jobseeker/dashboard')) {
    requireRole(['jobseeker']);

    async function loadDashboard() {
        try {
            // Load applications
            const applications = await apiRequest('/api/jobseeker/applications/', 'GET');

            if (applications) {
                const appList = Array.isArray(applications) ? applications : (applications.results || []);
                document.getElementById('totalApplications').textContent = appList.length;

                // Display recent applications
                const recentDiv = document.getElementById('recentApplications');
                if (appList.length === 0) {
                    recentDiv.innerHTML = '<p class="text-muted">No applications yet. Start searching for jobs!</p>';
                } else {
                    recentDiv.innerHTML = appList.slice(0, 5).map(app => `
                        <div class="border-bottom py-3">
                            <h6>${app.job ? app.job.title : 'Job'}</h6>
                            <p class="text-muted mb-1">${app.job && app.job.employer ? app.job.employer.company_name : ''}</p>
                            <small class="text-muted">Applied on ${formatDate(app.applied_at)}</small>
                        </div>
                    `).join('');
                }
            }

            // Load total jobs count
            const jobs = await apiRequest('/api/jobs/', 'GET', null, false);
            if (jobs) {
                const jobList = Array.isArray(jobs) ? jobs : (jobs.results || []);
                document.getElementById('availableJobs').textContent = jobList.length;
            }

        } catch (error) {
            showAlert('Error loading dashboard', 'danger');
            console.error(error);
        }
    }

    loadDashboard();
}

// Job search functionality
if (window.location.pathname.includes('/jobseeker/search')) {
    let allJobs = [];

    async function loadJobs() {
        try {
            const jobs = await apiRequest('/api/jobs/', 'GET', null, false);
            if (jobs) {
                allJobs = Array.isArray(jobs) ? jobs : (jobs.results || []);
                displayJobs(allJobs);
            }
        } catch (error) {
            showAlert('Error loading jobs', 'danger');
            console.error(error);
        }
    }

    function displayJobs(jobs) {
        const container = document.getElementById('jobListings');
        if (!container) return;

        if (!jobs || jobs.length === 0) {
            container.innerHTML = '<div class="alert alert-info">No jobs found matching your criteria.</div>';
            return;
        }

        container.innerHTML = jobs.map(job => `
            <div class="card job-card mb-3">
                <div class="card-body">
                    <div class="d-flex justify-content-between align-items-start">
                        <div>
                            <h5>${job.title}</h5>
                            <p class="text-muted">${job.employer ? job.employer.company_name : ''}</p>
                            <div class="job-meta">
                                <span><i class="bi bi-geo-alt"></i> ${job.location || ''}</span>
                                <span><i class="bi bi-briefcase"></i> ${job.employment_type || ''}</span>
                                ${job.salary_min ? `<span><i class="bi bi-cash"></i> ${job.salary_min}${job.salary_max ? ' - ' + job.salary_max : ''}</span>` : ''}
                            </div>
                            <p class="mt-2">${(job.description || '').substring(0, 150)}...</p>
                        </div>
                        <button class="btn btn-primary" onclick="applyForJob(${job.id})">
                            Apply Now
                        </button>
                    </div>
                </div>
            </div>
        `).join('');
    }

    window.searchJobs = function () {
        const keyword = (document.getElementById('searchKeyword')?.value || '').toLowerCase();
        const location = (document.getElementById('searchLocation')?.value || '').toLowerCase();

        const filtered = allJobs.filter(job => {
            const matchKeyword = !keyword || (job.title || '').toLowerCase().includes(keyword) || (job.description || '').toLowerCase().includes(keyword);
            const matchLocation = !location || (job.location || '').toLowerCase().includes(location);

            return matchKeyword && matchLocation;
        });

        displayJobs(filtered);
    };

    window.applyForJob = async function (jobId) {
        if (!isLoggedIn()) {
            showAlert('Please login to apply for jobs.', 'warning');
            setTimeout(() => window.location.href = '/auth/login', 1500);
            return;
        }

        if (!confirm('Are you sure you want to apply for this job?')) return;

        try {
            const result = await apiRequest('/api/jobseeker/apply/', 'POST', { job_id: jobId });
            if (result) {
                showAlert('Application submitted successfully!', 'success');
            }
        } catch (error) {
            showAlert(error.message || 'Error submitting application', 'danger');
            console.error(error);
        }
    };

    loadJobs();
}

// View applications
if (window.location.pathname.includes('/jobseeker/applications')) {
    requireRole(['jobseeker']);

    async function loadApplications() {
        try {
            const applications = await apiRequest('/api/jobseeker/applications/', 'GET');
            if (applications) {
                const appList = Array.isArray(applications) ? applications : (applications.results || []);
                displayApplications(appList);
            }
        } catch (error) {
            showAlert('Error loading applications', 'danger');
        }
    }

    function displayApplications(applications) {
        const container = document.getElementById('applicationsList');
        if (!container) return;

        if (!applications || applications.length === 0) {
            container.innerHTML = '<div class="alert alert-info">You haven\'t applied to any jobs yet.</div>';
            return;
        }

        const table = `
            <table class="table">
                <thead>
                    <tr>
                        <th>Job Title</th>
                        <th>Company</th>
                        <th>Location</th>
                        <th>Applied Date</th>
                    </tr>
                </thead>
                <tbody>
                    ${applications.map(app => `
                        <tr>
                            <td>${app.job ? app.job.title : 'N/A'}</td>
                            <td>${app.job && app.job.employer ? app.job.employer.company_name : 'N/A'}</td>
                            <td>${app.job ? app.job.location : 'N/A'}</td>
                            <td>${formatDate(app.applied_at)}</td>
                        </tr>
                    `).join('')}
                </tbody>
            </table>
        `;

        container.innerHTML = table;
    }

    loadApplications();
}
