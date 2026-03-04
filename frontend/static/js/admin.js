// Admin JavaScript — uses apiRequest(url, method, data, requiresAuth)

// ==================== ADMIN DASHBOARD ====================
if (window.location.pathname.includes('/admin/dashboard') || window.location.pathname.includes('/admin/home')) {

    async function loadAdminStats() {
        try {
            const stats = await apiRequest('/api/admin/dashboard/', 'GET');
            if (stats) {
                // Update stat elements if they exist
                const set = (id, val) => {
                    const el = document.getElementById(id);
                    if (el) el.textContent = val;
                };

                set('totalUsers', stats.total_users || 0);
                set('totalJobs', stats.total_jobs || 0);
                set('totalApplications', stats.total_applications || 0);
                set('blockedUsers', stats.blocked_users || 0);

                // User distribution chart (progress bars)
                const distDiv = document.getElementById('userDistribution');
                if (distDiv) {
                    const total = stats.total_users || 1;
                    const seekers = stats.total_jobseekers || 0;
                    const employers = stats.total_employers || 0;
                    const admins = total - seekers - employers;

                    distDiv.innerHTML = `
                        <div class="mb-3">
                            <div class="d-flex justify-content-between mb-1">
                                <small class="fw-semibold">Job Seekers</small>
                                <small class="text-muted">${seekers}</small>
                            </div>
                            <div class="progress-bar-thin">
                                <div class="fill" style="width: ${(seekers / total * 100).toFixed(0)}%; background: var(--primary);"></div>
                            </div>
                        </div>
                        <div class="mb-3">
                            <div class="d-flex justify-content-between mb-1">
                                <small class="fw-semibold">Employers</small>
                                <small class="text-muted">${employers}</small>
                            </div>
                            <div class="progress-bar-thin">
                                <div class="fill" style="width: ${(employers / total * 100).toFixed(0)}%; background: var(--secondary);"></div>
                            </div>
                        </div>
                        <div>
                            <div class="d-flex justify-content-between mb-1">
                                <small class="fw-semibold">Admins</small>
                                <small class="text-muted">${admins}</small>
                            </div>
                            <div class="progress-bar-thin">
                                <div class="fill" style="width: ${(admins / total * 100).toFixed(0)}%; background: var(--gray-600);"></div>
                            </div>
                        </div>`;
                }
            }
        } catch (error) {
            console.error('Error loading admin dashboard:', error);
        }
    }

    async function loadRecentActivity() {
        try {
            const activities = await apiRequest('/api/admin/actions/', 'GET');
            const container = document.getElementById('recentActivity');

            if (container && activities) {
                if (activities.length === 0) {
                    container.innerHTML = '<p class="text-muted text-center py-3">No recent activity.</p>';
                } else {
                    container.innerHTML = activities.slice(0, 5).map(action => {
                        let icon = 'bi-activity';
                        let color = 'primary';

                        if (action.action_type === 'blocked') { icon = 'bi-shield-lock-fill'; color = 'danger'; }
                        else if (action.action_type === 'unblocked') { icon = 'bi-shield-check'; color = 'success'; }
                        else if (action.action_type === 'deleted_job') { icon = 'bi-trash-fill'; color = 'warning'; }

                        return `
                        <div class="d-flex gap-3 mb-3 pb-3 border-bottom">
                            <div class="icon-box" style="width:36px;height:36px;border-radius:8px;background:var(--${color});color:white;display:flex;align-items:center;justify-content:center;flex-shrink:0;">
                                <i class="bi ${icon}"></i>
                            </div>
                            <div>
                                <p class="mb-1 fw-semibold text-dark" style="font-size:0.9rem;">${action.reason || action.action_type}</p>
                                <small class="text-muted">by ${action.admin?.username || 'System'} • ${formatDate(action.timestamp)}</small>
                            </div>
                        </div>`;
                    }).join('');
                }
            }
        } catch (error) {
            console.error('Error loading recent activity:', error);
        }
    }

    loadAdminStats();
    loadRecentActivity();
}

// ==================== USER MANAGEMENT ====================
if (window.location.pathname.includes('/admin/users')) {
    requireRole(['admin']);

    let allUsers = [];

    async function loadUsers() {
        try {
            const users = await apiRequest('/api/admin/users/', 'GET');
            if (users) {
                allUsers = users;
                displayUsers(allUsers);
            }
        } catch (error) {
            showAlert('Error loading users', 'danger');
        }
    }

    function displayUsers(users) {
        const container = document.getElementById('usersList');

        if (!users || users.length === 0) {
            container.innerHTML = '<p class="text-muted text-center py-3">No users found.</p>';
            return;
        }

        // Update counts
        const countEl = document.getElementById('usersCount');
        if (countEl) countEl.textContent = users.length;

        container.innerHTML = `
            <div class="table-wrapper">
                <table class="table">
                    <thead>
                        <tr>
                            <th>User</th>
                            <th>Email</th>
                            <th>Role</th>
                            <th>Status</th>
                            <th>Action</th>
                        </tr>
                    </thead>
                    <tbody>
                        ${users.map(profile => `
                            <tr>
                                <td>
                                    <div class="d-flex align-items-center gap-2">
                                        <div class="icon-box" style="width:32px;height:32px;border-radius:50%;background:var(--primary-gradient);font-size:0.75rem;display:flex;align-items:center;justify-content:center;color:white;">
                                            ${(profile.user.username || '?')[0].toUpperCase()}
                                        </div>
                                        <strong>${profile.user.username}</strong>
                                    </div>
                                </td>
                                <td>${profile.user.email || '—'}</td>
                                <td><span class="badge badge-primary" style="font-size:0.75rem;">${profile.role}</span></td>
                                <td>
                                    ${profile.is_blocked
                ? '<span class="badge badge-danger" style="font-size:0.75rem;">Blocked</span>'
                : '<span class="badge badge-success" style="font-size:0.75rem;">Active</span>'}
                                </td>
                                <td>
                                    <button class="btn btn-sm ${profile.is_blocked ? 'btn-success' : 'btn-danger'}"
                                            onclick="toggleBlockUser(${profile.user.id}, ${profile.is_blocked})"
                                            style="padding:0.3rem 0.7rem; font-size:0.8rem;">
                                        <i class="bi ${profile.is_blocked ? 'bi-unlock' : 'bi-lock'}"></i>
                                        ${profile.is_blocked ? 'Unblock' : 'Block'}
                                    </button>
                                </td>
                            </tr>
                        `).join('')}
                    </tbody>
                </table>
            </div>`;
    }

    // Filters
    document.getElementById('roleFilter')?.addEventListener('change', filterUsers);
    document.getElementById('statusFilter')?.addEventListener('change', filterUsers);
    document.getElementById('searchInput')?.addEventListener('input', filterUsers);

    function filterUsers() {
        const role = document.getElementById('roleFilter')?.value || '';
        const status = document.getElementById('statusFilter')?.value || '';
        const search = (document.getElementById('searchInput')?.value || '').toLowerCase();

        let filtered = allUsers;

        if (role) filtered = filtered.filter(u => u.role === role);
        if (status) filtered = filtered.filter(u => u.is_blocked === (status === 'true'));
        if (search) filtered = filtered.filter(u =>
            u.user.username.toLowerCase().includes(search) ||
            (u.user.email || '').toLowerCase().includes(search)
        );

        displayUsers(filtered);
    }

    window.toggleBlockUser = async function (userId, isCurrentlyBlocked) {
        const action = isCurrentlyBlocked ? 'unblock' : 'block';
        const reason = prompt(`Reason to ${action} this user:`);
        if (!reason) return;

        try {
            await apiRequest('/api/admin/users/block/', 'POST', {
                user_id: userId,
                reason: reason
            });
            showAlert(`User ${action}ed successfully`, 'success');
            loadUsers();
        } catch (error) {
            showAlert(`Failed to ${action} user`, 'danger');
        }
    };

    loadUsers();
}

// ==================== JOB MANAGEMENT ====================
if (window.location.pathname.includes('/admin/jobs')) {
    requireRole(['admin']);

    let allJobs = [];

    async function loadJobs() {
        try {
            const jobs = await apiRequest('/api/admin/jobs/', 'GET');
            if (jobs) {
                allJobs = jobs;
                displayJobs(allJobs);
            }
        } catch (error) {
            showAlert('Error loading jobs', 'danger');
        }
    }

    function displayJobs(jobs) {
        const container = document.getElementById('jobsList');

        const countEl = document.getElementById('jobsCount');
        if (countEl) countEl.textContent = jobs.length;

        if (!jobs || jobs.length === 0) {
            container.innerHTML = '<p class="text-muted text-center py-3">No jobs found.</p>';
            return;
        }

        container.innerHTML = `
            <div class="table-wrapper">
                <table class="table">
                    <thead>
                        <tr>
                            <th>Title</th>
                            <th>Company</th>
                            <th>Location</th>
                            <th>Status</th>
                            <th>Posted</th>
                            <th>Action</th>
                        </tr>
                    </thead>
                    <tbody>
                        ${jobs.map(job => `
                            <tr>
                                <td><strong>${job.title}</strong></td>
                                <td>${job.employer?.company_name || '—'}</td>
                                <td>${job.location || '—'}</td>
                                <td>
                                    ${job.is_active
                ? '<span class="badge badge-success" style="font-size:0.75rem;">Active</span>'
                : '<span class="badge" style="background:var(--gray-400);color:white;font-size:0.75rem;">Inactive</span>'}
                                </td>
                                <td><small class="text-muted">${formatDate(job.created_at)}</small></td>
                                <td>
                                    <button class="btn btn-sm btn-danger" onclick="deleteJob(${job.id})"
                                            style="padding:0.3rem 0.7rem; font-size:0.8rem;">
                                        <i class="bi bi-trash"></i> Delete
                                    </button>
                                </td>
                            </tr>
                        `).join('')}
                    </tbody>
                </table>
            </div>`;
    }

    // Search / Filters
    document.getElementById('jobSearchInput')?.addEventListener('input', filterJobs);
    document.getElementById('jobStatusFilter')?.addEventListener('change', filterJobs);

    function filterJobs() {
        const search = (document.getElementById('jobSearchInput')?.value || '').toLowerCase();
        const status = document.getElementById('jobStatusFilter')?.value || '';

        let filtered = allJobs;
        if (search) filtered = filtered.filter(j =>
            j.title.toLowerCase().includes(search) ||
            (j.employer?.company_name || '').toLowerCase().includes(search)
        );
        if (status === 'active') filtered = filtered.filter(j => j.is_active);
        if (status === 'inactive') filtered = filtered.filter(j => !j.is_active);

        displayJobs(filtered);
    }

    window.deleteJob = async function (jobId) {
        if (!confirm('Are you sure you want to delete this job?')) return;

        try {
            await apiRequest(`/api/admin/jobs/${jobId}/delete/`, 'DELETE');
            showAlert('Job deleted successfully', 'success');
            loadJobs();
        } catch (error) {
            showAlert('Error deleting job', 'danger');
        }
    };

    loadJobs();
}

// ==================== ADMIN AUTHENTICATION ====================
function handleAdminLogin() {
    const form = document.getElementById('adminLoginForm');
    if (form) {
        form.addEventListener('submit', async (e) => {
            e.preventDefault();

            const btn = form.querySelector('button');
            const spinner = document.getElementById('submitSpinner');
            const btnText = document.getElementById('submitText');

            // UI Loading State
            if (btn) btn.disabled = true;
            if (spinner) spinner.style.display = 'inline-block';
            if (btnText) btnText.textContent = 'Logging in...';

            const formData = new FormData(form);
            const data = Object.fromEntries(formData);

            try {
                const result = await apiRequest('/api/auth/login/', 'POST', data, false);

                if (result && result.access) {
                    if (result.role !== 'admin') {
                        if (typeof toast !== 'undefined') toast.show('Access Denied. Admin privileges required.', 'error');
                        else alert('Access Denied');
                        localStorage.removeItem('access_token');
                        return;
                    }

                    localStorage.setItem('access_token', result.access);
                    localStorage.setItem('refresh_token', result.refresh);
                    localStorage.setItem('user_role', result.role);
                    localStorage.setItem('user_data', JSON.stringify(result.user));

                    if (typeof toast !== 'undefined') toast.show('Login successful!', 'success');
                    setTimeout(() => window.location.href = '/admin/dashboard', 1000);
                }
            } catch (error) {
                console.error('Login error:', error);
            } finally {
                if (btn) btn.disabled = false;
                if (spinner) spinner.style.display = 'none';
                if (btnText) btnText.textContent = 'Login to Dashboard';
            }
        });
    }
}

function handleAdminRegister() {
    const form = document.getElementById('adminRegisterForm');
    if (form) {
        form.addEventListener('submit', async (e) => {
            e.preventDefault();

            const btn = form.querySelector('button');
            const spinner = document.getElementById('submitSpinner');
            const btnText = document.getElementById('submitText');

            // UI Loading State
            if (btn) btn.disabled = true;
            if (spinner) spinner.style.display = 'inline-block';
            if (btnText) btnText.textContent = 'Creating Account...';

            const formData = new FormData(form);
            const data = Object.fromEntries(formData);

            data.role = 'admin';

            // Handle Secret Key if implemented in backend (placeholder for now)
            // if (data.secret_key !== 'SECRET') { alert('Invalid Secret Key'); return; }
            delete data.secret_key; // Remove before sending to avoid API error if not expected

            try {
                const result = await apiRequest('/api/auth/register/', 'POST', data, false);

                if (result) {
                    if (typeof toast !== 'undefined') toast.show('Admin account created! Please login.', 'success');
                    else alert('Admin account created!');
                    setTimeout(() => window.location.href = '/admin/login', 1500);
                }
            } catch (error) {
                console.error('Registration error:', error);
            } finally {
                if (btn) btn.disabled = false;
                if (spinner) spinner.style.display = 'none';
                if (btnText) btnText.textContent = 'Create Admin Account';
            }
        });
    }
}
