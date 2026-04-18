/* ========================================
   EMAIL VERIFICATION - COUNTDOWN TIMER
   ======================================== */

class EmailVerificationTimer {
    constructor(duration = 3600) { // Default 1 hour in seconds
        this.duration = duration;
        this.remainingTime = duration;
        this.timerElement = document.getElementById('timer-display');
        this.progressBar = document.getElementById('progress-bar');
        this.resendButton = document.getElementById('resend-btn');
        this.timerInterval = null;
        this.isExpired = false;
    }

    start() {
        this.updateDisplay();
        this.updateProgressBar();
        
        this.timerInterval = setInterval(() => {
            this.remainingTime--;
            
            if (this.remainingTime <= 0) {
                this.expire();
            } else {
                this.updateDisplay();
                this.updateProgressBar();
            }
        }, 1000);
    }

    updateDisplay() {
        const hours = Math.floor(this.remainingTime / 3600);
        const minutes = Math.floor((this.remainingTime % 3600) / 60);
        const seconds = this.remainingTime % 60;

        const formattedTime = `${this.pad(hours)}:${this.pad(minutes)}:${this.pad(seconds)}`;
        
        if (this.timerElement) {
            this.timerElement.textContent = formattedTime;
            
            // Change color when time is running out (last 5 minutes)
            if (this.remainingTime <= 300) {
                this.timerElement.style.background = 'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)';
                this.timerElement.style.webkitBackgroundClip = 'text';
                this.timerElement.style.webkitTextFillColor = 'transparent';
            }
        }
    }

    updateProgressBar() {
        if (this.progressBar) {
            const percentage = (this.remainingTime / this.duration) * 100;
            this.progressBar.style.width = `${percentage}%`;
            
            // Change color when time is running out
            if (this.remainingTime <= 300) {
                this.progressBar.style.background = 'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)';
            }
        }
    }

    expire() {
        clearInterval(this.timerInterval);
        this.isExpired = true;
        
        if (this.timerElement) {
            const container = this.timerElement.parentElement;
            container.innerHTML = `
                <p class="timer-expired">
                    ⚠️ Verification link has expired
                </p>
                <p style="color: var(--text-secondary); font-size: 0.9rem; margin-top: 0.5rem;">
                    Please request a new verification email
                </p>
            `;
        }
        
        if (this.resendButton) {
            this.resendButton.disabled = false;
            this.resendButton.textContent = 'Request New Verification Email';
        }
        
        // Show notification
        this.showNotification('Verification link expired', 'danger');
    }

    pad(num) {
        return num.toString().padStart(2, '0');
    }

    showNotification(message, type = 'info') {
        const notification = document.createElement('div');
        notification.className = `alert alert-${type}`;
        notification.textContent = message;
        notification.style.position = 'fixed';
        notification.style.top = '20px';
        notification.style.right = '20px';
        notification.style.zIndex = '9999';
        notification.style.minWidth = '300px';
        
        document.body.appendChild(notification);
        
        setTimeout(() => {
            notification.style.animation = 'slideOutRight 0.4s ease';
            setTimeout(() => notification.remove(), 400);
        }, 3000);
    }
}

/* ========================================
   RESEND EMAIL FUNCTIONALITY
   ======================================== */

function setupResendButton() {
    const resendBtn = document.getElementById('resend-btn');
    if (!resendBtn) return;

    let cooldownTime = 60; // 60 seconds cooldown
    let cooldownInterval = null;

    resendBtn.addEventListener('click', async function() {
        if (this.disabled) return;

        try {
            // Disable button and start cooldown
            this.disabled = true;
            const originalText = this.textContent;
            
            // Show loading state
            this.innerHTML = `
                <span class="loading-dots">
                    <span></span>
                    <span></span>
                    <span></span>
                </span>
                Sending...
            `;

            // Simulate API call (replace with actual endpoint)
            const response = await fetch('/resend-verification', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
            });

            if (response.ok) {
                showNotification('Verification email sent successfully!', 'success');
                
                // Start cooldown
                let remaining = cooldownTime;
                this.textContent = `Resend in ${remaining}s`;
                
                cooldownInterval = setInterval(() => {
                    remaining--;
                    this.textContent = `Resend in ${remaining}s`;
                    
                    if (remaining <= 0) {
                        clearInterval(cooldownInterval);
                        this.disabled = false;
                        this.textContent = originalText;
                    }
                }, 1000);
            } else {
                throw new Error('Failed to send email');
            }
        } catch (error) {
            console.error('Error:', error);
            showNotification('Failed to send email. Please try again.', 'danger');
            this.disabled = false;
            this.textContent = 'Resend Verification Email';
        }
    });
}

function showNotification(message, type = 'info') {
    const notification = document.createElement('div');
    notification.className = `alert alert-${type}`;
    notification.textContent = message;
    notification.style.position = 'fixed';
    notification.style.top = '20px';
    notification.style.right = '20px';
    notification.style.zIndex = '9999';
    notification.style.minWidth = '300px';
    
    document.body.appendChild(notification);
    
    setTimeout(() => {
        notification.style.opacity = '0';
        notification.style.transform = 'translateX(400px)';
        setTimeout(() => notification.remove(), 400);
    }, 3000);
}

/* ========================================
   SUCCESS PAGE CONFETTI ANIMATION
   ======================================== */

function createConfetti() {
    const colors = ['#667eea', '#764ba2', '#f5576c', '#4facfe', '#00f2fe'];
    const confettiCount = 50;
    
    for (let i = 0; i < confettiCount; i++) {
        const confetti = document.createElement('div');
        confetti.className = 'success-confetti';
        confetti.style.left = Math.random() * 100 + '%';
        confetti.style.background = colors[Math.floor(Math.random() * colors.length)];
        confetti.style.animationDelay = Math.random() * 3 + 's';
        confetti.style.animation = `confetti ${3 + Math.random() * 2}s linear forwards`;
        
        document.body.appendChild(confetti);
        
        setTimeout(() => confetti.remove(), 5000);
    }
}

/* ========================================
   INITIALIZE ON PAGE LOAD
   ======================================== */

document.addEventListener('DOMContentLoaded', function() {
    // Initialize timer if on waiting page
    const timerDisplay = document.getElementById('timer-display');
    if (timerDisplay) {
        const timer = new EmailVerificationTimer(3600); // 1 hour
        timer.start();
    }
    
    // Setup resend button
    setupResendButton();
    
    // Create confetti if on success page
    const successPage = document.querySelector('.verification-icon.success');
    if (successPage) {
        setTimeout(() => createConfetti(), 500);
    }
});

/* ========================================
   UTILITY FUNCTIONS
   ======================================== */

// Auto-redirect after successful verification
function autoRedirect(url, delay = 5000) {
    let countdown = delay / 1000;
    const redirectMsg = document.getElementById('redirect-message');
    
    if (redirectMsg) {
        const interval = setInterval(() => {
            countdown--;
            redirectMsg.textContent = `Redirecting to login in ${countdown} seconds...`;
            
            if (countdown <= 0) {
                clearInterval(interval);
                window.location.href = url;
            }
        }, 1000);
    } else {
        setTimeout(() => {
            window.location.href = url;
        }, delay);
    }
}

// Check verification status (polling)
function checkVerificationStatus(email) {
    const checkInterval = setInterval(async () => {
        try {
            const response = await fetch(`/check-verification?email=${encodeURIComponent(email)}`);
            const data = await response.json();
            
            if (data.verified) {
                clearInterval(checkInterval);
                showNotification('Email verified successfully!', 'success');
                setTimeout(() => {
                    window.location.href = '/login';
                }, 2000);
            }
        } catch (error) {
            console.error('Error checking verification status:', error);
        }
    }, 5000); // Check every 5 seconds
}
