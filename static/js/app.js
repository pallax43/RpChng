// I Ching Oracle App JavaScript

// Initialize application when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
});

function initializeApp() {
    // Initialize tooltips
    initializeTooltips();
    
    // Initialize form handlers
    initializeFormHandlers();
    
    // Initialize navigation
    initializeNavigation();
    
    // Initialize animations
    initializeAnimations();
}

// Tooltip initialization
function initializeTooltips() {
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
}

// Form handling
function initializeFormHandlers() {
    const divinationForm = document.getElementById('divinationForm');
    if (divinationForm) {
        divinationForm.addEventListener('submit', handleDivinationSubmit);
    }
    
    // Auto-resize textarea
    const questionTextarea = document.getElementById('question');
    if (questionTextarea) {
        questionTextarea.addEventListener('input', autoResizeTextarea);
    }
}

function handleDivinationSubmit(event) {
    const submitBtn = document.getElementById('submitBtn');
    const question = document.getElementById('question').value.trim();
    
    // Validate question
    if (question.length < 10) {
        event.preventDefault();
        showAlert('Please provide a more detailed question (at least 10 characters).', 'warning');
        return;
    }
    
    // Show loading state
    if (submitBtn) {
        submitBtn.innerHTML = '<i data-feather="loader" class="me-2"></i>Consulting the Oracle...';
        submitBtn.disabled = true;
        feather.replace();
    }
    
    // Form will submit normally, loading modal will be shown by template
}

function autoResizeTextarea(event) {
    const textarea = event.target;
    textarea.style.height = 'auto';
    textarea.style.height = textarea.scrollHeight + 'px';
}

// Navigation handling
function initializeNavigation() {
    // Highlight active nav item
    const currentPath = window.location.pathname;
    const navLinks = document.querySelectorAll('.navbar-nav .nav-link');
    
    navLinks.forEach(link => {
        if (link.getAttribute('href') === currentPath) {
            link.classList.add('active');
        }
    });
}

// History functionality
function showHistory() {
    const historyModal = new bootstrap.Modal(document.getElementById('historyModal'));
    const historyContent = document.getElementById('historyContent');
    
    // Show loading state
    historyContent.innerHTML = `
        <div class="text-center">
            <div class="spinner-border text-primary" role="status">
                <span class="visually-hidden">Loading...</span>
            </div>
            <p class="mt-3 text-muted">Loading your divination history...</p>
        </div>
    `;
    
    historyModal.show();
    
    // Fetch history
    fetch('/api/history')
        .then(response => response.json())
        .then(data => displayHistory(data))
        .catch(error => {
            console.error('Error fetching history:', error);
            historyContent.innerHTML = `
                <div class="text-center text-danger">
                    <i data-feather="alert-circle" class="mb-3" style="width: 3rem; height: 3rem;"></i>
                    <p>Failed to load history. Please try again.</p>
                </div>
            `;
            feather.replace();
        });
}

function displayHistory(historyData) {
    const historyContent = document.getElementById('historyContent');
    
    if (!historyData || historyData.length === 0) {
        historyContent.innerHTML = `
            <div class="text-center text-muted">
                <i data-feather="clock" class="mb-3" style="width: 3rem; height: 3rem;"></i>
                <p>No divination history found.</p>
                <p class="small">Your readings will appear here after you ask your first question.</p>
            </div>
        `;
        feather.replace();
        return;
    }
    
    let historyHTML = '<div class="list-group list-group-flush">';
    
    historyData.forEach(item => {
        historyHTML += `
            <div class="list-group-item history-item p-3">
                <div class="d-flex justify-content-between align-items-start">
                    <div class="flex-grow-1">
                        <h6 class="mb-1 text-primary">
                            <i data-feather="hexagon" class="me-1" style="width: 1rem; height: 1rem;"></i>
                             ${item.hexagram_name}
                        </h6>
                        <p class="mb-1 text-truncate" style="max-width: 400px;">
                            ${item.question}
                        </p>
                        <small class="text-muted">
                            <i data-feather="clock" class="me-1" style="width: 0.8rem; height: 0.8rem;"></i>
                            ${formatDate(item.timestamp)}
                        </small>
                    </div>
                    <span class="badge bg-secondary">
                        #${item.hexagram_number}
                    </span>
                </div>
            </div>
        `;
    });
    
    historyHTML += '</div>';
    
    if (historyData.length >= 10) {
        historyHTML += `
            <div class="text-center mt-3">
                <small class="text-muted">
                    <i data-feather="info" class="me-1" style="width: 0.8rem; height: 0.8rem;"></i>
                    Showing your 10 most recent readings
                </small>
            </div>
        `;
    }
    
    historyContent.innerHTML = historyHTML;
    feather.replace();
}

function formatDate(dateString) {
    const date = new Date(dateString);
    const now = new Date();
    const diffTime = Math.abs(now - date);
    const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24));
    
    if (diffDays === 1) {
        return 'Today';
    } else if (diffDays === 2) {
        return 'Yesterday';
    } else if (diffDays <= 7) {
        return `${diffDays - 1} days ago`;
    } else {
        return date.toLocaleDateString();
    }
}

// Alert utility
function showAlert(message, type = 'info') {
    const alertContainer = document.createElement('div');
    alertContainer.className = `alert alert-${type} alert-dismissible fade show`;
    alertContainer.innerHTML = `
        <i data-feather="alert-circle" class="me-2"></i>
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    // Insert at top of main content
    const mainContent = document.querySelector('main');
    if (mainContent) {
        mainContent.insertBefore(alertContainer, mainContent.firstChild);
        feather.replace();
        
        // Auto-dismiss after 5 seconds
        setTimeout(() => {
            if (alertContainer.parentNode) {
                alertContainer.remove();
            }
        }, 5000);
    }
}

// Animation utilities
function initializeAnimations() {
    // Animate elements on scroll
    const observerOptions = {
        threshold: 0.1,
        rootMargin: '0px 0px -50px 0px'
    };
    
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.style.opacity = '1';
                entry.target.style.transform = 'translateY(0)';
            }
        });
    }, observerOptions);
    
    // Observe elements for scroll animation
    const animateElements = document.querySelectorAll('.card, .feature-card');
    animateElements.forEach(el => {
        el.style.opacity = '0';
        el.style.transform = 'translateY(20px)';
        el.style.transition = 'opacity 0.6s ease, transform 0.6s ease';
        observer.observe(el);
    });
}

// Hexagram utilities
function getHexagramInfo(hexagramNumber) {
    return fetch(`/api/hexagram/${hexagramNumber}`)
        .then(response => response.json())
        .catch(error => {
            console.error('Error fetching hexagram info:', error);
            return null;
        });
}

// Keyboard shortcuts
document.addEventListener('keydown', function(event) {
    // Ctrl/Cmd + Enter to submit divination form
    if ((event.ctrlKey || event.metaKey) && event.key === 'Enter') {
        const divinationForm = document.getElementById('divinationForm');
        if (divinationForm && document.activeElement.tagName === 'TEXTAREA') {
            event.preventDefault();
            divinationForm.submit();
        }
    }
    
    // Escape to close modals
    if (event.key === 'Escape') {
        const openModals = document.querySelectorAll('.modal.show');
        openModals.forEach(modal => {
            const modalInstance = bootstrap.Modal.getInstance(modal);
            if (modalInstance) {
                modalInstance.hide();
            }
        });
    }
});

// Copy functionality for sharing readings
function copyReading() {
    const question = document.querySelector('.bg-light.rounded-3 em')?.textContent || '';
    const hexagramName = document.querySelector('.text-primary')?.textContent || '';
    const interpretation = document.querySelector('.interpretation-content')?.textContent || '';
    
    const readingText = `I Ching Reading\n\nQuestion: ${question}\nHexagram: ${hexagramName}\n\nInterpretation:\n${interpretation}\n\n— Generated by I Ching Oracle`;
    
    if (navigator.clipboard) {
        navigator.clipboard.writeText(readingText).then(() => {
            showAlert('Reading copied to clipboard!', 'success');
        }).catch(err => {
            console.error('Failed to copy: ', err);
            showAlert('Failed to copy reading. Please select and copy manually.', 'warning');
        });
    } else {
        // Fallback for older browsers
        const textArea = document.createElement('textarea');
        textArea.value = readingText;
        textArea.style.position = 'fixed';
        textArea.style.opacity = '0';
        document.body.appendChild(textArea);
        textArea.select();
        
        try {
            document.execCommand('copy');
            showAlert('Reading copied to clipboard!', 'success');
        } catch (err) {
            showAlert('Failed to copy reading. Please select and copy manually.', 'warning');
        }
        
        document.body.removeChild(textArea);
    }
}

// Local storage utilities for offline functionality
function saveToLocalStorage(key, data) {
    try {
        localStorage.setItem(key, JSON.stringify(data));
    } catch (error) {
        console.error('Error saving to localStorage:', error);
    }
}

function getFromLocalStorage(key) {
    try {
        const data = localStorage.getItem(key);
        return data ? JSON.parse(data) : null;
    } catch (error) {
        console.error('Error reading from localStorage:', error);
        return null;
    }
}

// Service worker registration for potential PWA functionality
if ('serviceWorker' in navigator) {
    window.addEventListener('load', () => {
        // Register service worker if available
        // This would be implemented for offline functionality
    });
}

// Performance monitoring
function trackPerformance() {
    if (window.performance && window.performance.timing) {
        window.addEventListener('load', () => {
            const timing = window.performance.timing;
            const loadTime = timing.loadEventEnd - timing.navigationStart;
            
            // Log performance metrics (could be sent to analytics)
            console.log(`Page load time: ${loadTime}ms`);
        });
    }
}

trackPerformance();

// Export functions for testing or external use
window.IChingApp = {
    showHistory,
    copyReading,
    getHexagramInfo,
    showAlert
};
