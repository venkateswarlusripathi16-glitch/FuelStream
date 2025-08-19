// Main JavaScript for Fuel Delivery Portal

document.addEventListener('DOMContentLoaded', function() {
    // Initialize tooltips
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'))
    var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl)
    });

    // Auto-dismiss alerts after 5 seconds
    const alerts = document.querySelectorAll('.alert-dismissible');
    alerts.forEach(function(alert) {
        setTimeout(function() {
            const bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        }, 5000);
    });

    // Form validation enhancements
    const forms = document.querySelectorAll('.needs-validation');
    forms.forEach(function(form) {
        form.addEventListener('submit', function(event) {
            if (!form.checkValidity()) {
                event.preventDefault();
                event.stopPropagation();
            }
            form.classList.add('was-validated');
        });
    });

    // Phone number formatting
    const phoneInputs = document.querySelectorAll('input[name="phone"]');
    phoneInputs.forEach(function(input) {
        input.addEventListener('input', function(e) {
            let value = e.target.value.replace(/\D/g, '');
            if (value.length <= 10) {
                e.target.value = value;
            } else {
                e.target.value = value.slice(0, 10);
            }
        });
    });

    // Quantity input validation and formatting
    const quantityInputs = document.querySelectorAll('input[name="quantity"]');
    quantityInputs.forEach(function(input) {
        input.addEventListener('input', function(e) {
            let value = parseFloat(e.target.value);
            if (value < 5) {
                e.target.setCustomValidity('Minimum quantity is 5 liters');
            } else if (value > 500) {
                e.target.setCustomValidity('Maximum quantity is 500 liters');
            } else {
                e.target.setCustomValidity('');
            }
        });
    });

    // Smooth scrolling for anchor links
    const anchorLinks = document.querySelectorAll('a[href^="#"]');
    anchorLinks.forEach(function(link) {
        link.addEventListener('click', function(e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });

    // Loading state for forms
    const submitButtons = document.querySelectorAll('form button[type="submit"]');
    submitButtons.forEach(function(button) {
        const form = button.closest('form');
        form.addEventListener('submit', function(e) {
            if (form.checkValidity()) {
                button.disabled = true;
                const originalText = button.innerHTML;
                button.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Processing...';
                
                // Re-enable button after 5 seconds as fallback
                setTimeout(function() {
                    button.disabled = false;
                    button.innerHTML = originalText;
                }, 5000);
            }
        });
    });

    // Auto-refresh admin dashboard every 30 seconds
    if (window.location.pathname === '/admin') {
        let refreshInterval = setInterval(function() {
            // Only refresh if user is still on the page and not interacting
            if (document.visibilityState === 'visible') {
                const lastActivity = localStorage.getItem('lastActivity') || Date.now();
                if (Date.now() - lastActivity > 10000) { // 10 seconds of inactivity
                    window.location.reload();
                }
            }
        }, 30000);

        // Track user activity
        document.addEventListener('click', function() {
            localStorage.setItem('lastActivity', Date.now());
        });

        document.addEventListener('keypress', function() {
            localStorage.setItem('lastActivity', Date.now());
        });
    }

    // Confirmation for order status changes
    const statusForms = document.querySelectorAll('form[action*="update"]');
    statusForms.forEach(function(form) {
        form.addEventListener('submit', function(e) {
            const orderId = form.action.split('/').slice(-2, -1)[0];
            const newStatus = form.querySelector('select[name="status"]').value;
            
            if (!confirm(`Are you sure you want to change order #${orderId} status to "${newStatus}"?`)) {
                e.preventDefault();
            }
        });
    });

    // Copy order ID to clipboard
    const orderIdElements = document.querySelectorAll('[data-order-id]');
    orderIdElements.forEach(function(element) {
        element.addEventListener('click', function() {
            const orderId = element.dataset.orderId;
            navigator.clipboard.writeText(orderId).then(function() {
                // Show temporary tooltip
                const tooltip = new bootstrap.Tooltip(element, {
                    title: 'Order ID copied!',
                    trigger: 'manual'
                });
                tooltip.show();
                setTimeout(function() {
                    tooltip.dispose();
                }, 2000);
            });
        });
    });

    // Real-time search for admin orders (if implemented)
    const searchInput = document.querySelector('#orderSearch');
    if (searchInput) {
        searchInput.addEventListener('input', function(e) {
            const searchTerm = e.target.value.toLowerCase();
            const orderRows = document.querySelectorAll('tbody tr');
            
            orderRows.forEach(function(row) {
                const text = row.textContent.toLowerCase();
                if (text.includes(searchTerm)) {
                    row.style.display = '';
                } else {
                    row.style.display = 'none';
                }
            });
        });
    }

    // Initialize any additional components
    console.log('Fuel Delivery Portal initialized successfully');
});

// Utility functions
function formatCurrency(amount) {
    return new Intl.NumberFormat('en-IN', {
        style: 'currency',
        currency: 'INR',
        minimumFractionDigits: 2
    }).format(amount);
}

function formatDateTime(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-IN', {
        year: 'numeric',
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    });
}

// Export functions for global use
window.FuelPortal = {
    formatCurrency: formatCurrency,
    formatDateTime: formatDateTime
};
