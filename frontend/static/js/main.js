// API Configuration
const API_BASE = window.location.origin;

// ==================== AUTH HELPER FUNCTIONS ====================

// Store JWT tokens in localStorage
function setAuthToken(access, refresh) {
    localStorage.setItem('access_token', access);
    if (refresh) {
        localStorage.setItem('refresh_token', refresh);
    }
}

// Store user data in localStorage
function setUserData(user, role) {
    if (user) {
        localStorage.setItem('username', user.username || user);
        localStorage.setItem('user_id', user.id || '');
    }
    if (role) {
        localStorage.setItem('user_role', role);
    }
}

// Get role-specific home URL
function getRoleHomeUrl(role) {
    const homeUrls = {
        'jobseeker': '/jobseeker/home',
        'employer': '/employer/home',
        'admin': '/admin/home'
    };
    return homeUrls[role] || '/';
}

// Redirect to the appropriate role-based home page
function redirectToDashboard() {
    const role = localStorage.getItem('user_role');
    window.location.href = getRoleHomeUrl(role);
}

// Show alert message on auth pages
function showAlert(message, type) {
    // Try using toast first if available
    if (typeof toast !== 'undefined' && toast.show) {
        const toastType = type === 'danger' ? 'error' : type;
        toast.show(message, toastType);
        return;
    }

    // Fallback: insert a Bootstrap alert at the top of the form
    const existingAlert = document.querySelector('.alert-dynamic');
    if (existingAlert) existingAlert.remove();

    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible fade show alert-dynamic`;
    alertDiv.setAttribute('role', 'alert');
    alertDiv.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
    `;

    const form = document.querySelector('form');
    if (form) {
        form.parentNode.insertBefore(alertDiv, form);
    } else {
        const main = document.querySelector('main');
        if (main) main.prepend(alertDiv);
    }

    // Auto-dismiss after 5 seconds
    setTimeout(() => {
        if (alertDiv.parentNode) alertDiv.remove();
    }, 5000);
}

// API request with file upload (multipart/form-data)
async function apiRequestWithFile(url, formData) {
    const headers = {};
    const token = localStorage.getItem('access_token');
    if (token) {
        headers['Authorization'] = `Bearer ${token}`;
    }
    // Do NOT set Content-Type for multipart/form-data – browser sets it with boundary
    return await fetch(`${API_BASE}/api${url}`, {
        method: 'POST',
        headers,
        body: formData
    });
}

// ==================== UTILITY FUNCTIONS ====================

// Helper function to format dates
function formatDate(dateString) {
    const date = new Date(dateString);
    const now = new Date();
    const diffTime = Math.abs(now - date);
    const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24));

    if (diffDays === 0) return 'Today';
    if (diffDays === 1) return 'Yesterday';
    if (diffDays < 7) return `${diffDays} days ago`;
    if (diffDays < 30) return `${Math.floor(diffDays / 7)} weeks ago`;
    if (diffDays < 365) return `${Math.floor(diffDays / 30)} months ago`;
    return date.toLocaleDateString();
}

// ==================== API REQUEST HELPER ====================

async function apiRequest(url, method = 'GET', data = null, requiresAuth = true) {
    const headers = {
        'Content-Type': 'application/json',
    };

    if (requiresAuth) {
        const token = localStorage.getItem('access_token');
        if (token) {
            headers['Authorization'] = `Bearer ${token}`;
        }
    }

    const config = {
        method,
        headers,
    };

    if (data && method !== 'GET') {
        config.body = JSON.stringify(data);
    }

    try {
        const response = await fetch(`${API_BASE}${url}`, config);

        if (response.status === 401) {
            // Token expired or invalid
            localStorage.clear();
            if (typeof toast !== 'undefined') {
                toast.show('Session expired. Please login again.', 'warning');
            }
            setTimeout(() => window.location.href = '/auth/login', 1500);
            return null;
        }

        // Handle DELETE requests with no content
        if (response.status === 204) {
            return { success: true };
        }

        const result = await response.json();

        if (!response.ok) {
            const errorMsg = result.error || result.message || result.detail || 'An error occurred';
            if (typeof toast !== 'undefined') {
                toast.show(errorMsg, 'error');
            } else {
                console.error('API Error:', errorMsg);
            }
            throw new Error(errorMsg);
        }

        return result;
    } catch (error) {
        console.error('API Error:', error);
        if (error.message !== 'An error occurred') {
            if (typeof toast !== 'undefined' && !error.message.includes('Failed to fetch')) {
                toast.show(error.message || 'Network error occurred', 'error');
            }
        }
        throw error;
    }
}

// ==================== ROLE-BASED ACCESS CONTROL ====================

function requireRole(allowedRoles) {
    const role = localStorage.getItem('user_role');
    if (!role || !allowedRoles.includes(role)) {
        if (typeof toast !== 'undefined') {
            toast.show('Access denied. Please login with appropriate role.', 'error');
        }
        setTimeout(() => window.location.href = '/auth/login', 1500);
    }
}

// Check if user is logged in
function isLoggedIn() {
    return !!localStorage.getItem('access_token');
}

// Get current user role
function getUserRole() {
    return localStorage.getItem('user_role');
}

// ==================== LOGOUT ====================

function logout() {
    localStorage.clear();
    if (typeof toast !== 'undefined') {
        toast.show('Logged out successfully!', 'success');
    }
    setTimeout(() => window.location.href = '/auth/login', 1000);
}
