class FeedbackSystem {
    constructor() {
        this.sessionId = this.generateSessionId();
        this.clicks = [];
        this.scrollDepth = 0;
        this.feedbackOpen = false;
        this.initialize();
    }

    generateSessionId() {
        return 'session_' + Math.random().toString(36).substr(2, 9);
    }

    initialize() {
        this.createUI();
        this.attachEventListeners();
        this.startSession();
    }

    createUI() {
        // Main container
        const container = document.createElement('div');
        container.id = 'feedback-container';
        container.className = 'fixed bottom-8 right-8 z-50 flex flex-col items-end space-y-3';

        // Feedback form (initially hidden)
        container.innerHTML += `
            <div id="feedback-form" class="hidden bg-white rounded-lg shadow-xl w-80 p-6">
                <div class="flex justify-between items-center mb-4">
                    <h3 class="text-lg font-semibold">Send Feedback</h3>
                    <button id="feedback-close" class="text-gray-500 hover:text-gray-700">
                        <i class="fas fa-times"></i>
                    </button>
                </div>
                <div class="space-y-4">
                    <div>
                        <label class="block text-sm font-medium text-gray-700 mb-1">How would you rate your experience?</label>
                        <div class="flex space-x-2">
                            ${[1, 2, 3, 4, 5].map(i => `
                                <button class="rating-btn w-8 h-8 rounded-full border flex items-center justify-center hover:bg-blue-50" data-rating="${i}">
                                    ${i}
                                </button>
                            `).join('')}
                        </div>
                    </div>
                    <div>
                        <label for="feedback-text" class="block text-sm font-medium text-gray-700 mb-1">Your feedback</label>
                        <textarea id="feedback-text" rows="3" class="w-full border rounded-md p-2 text-sm" placeholder="What can we improve?"></textarea>
                    </div>
                    <button id="feedback-submit" class="w-full bg-blue-600 text-white py-2 px-4 rounded-md hover:bg-blue-700 transition-colors">
                        Send Feedback
                    </button>
                </div>
            </div>
            <button id="feedback-button" class="bg-blue-600 text-white rounded-full w-12 h-12 flex items-center justify-center shadow-lg hover:bg-blue-700 transition-colors">
                <i class="fas fa-comment-alt"></i>
            </button>
        `;

        document.body.appendChild(container);
        this.feedbackForm = document.getElementById('feedback-form');
    }

    attachEventListeners() {
        // Toggle feedback form
        document.getElementById('feedback-button').addEventListener('click', () => this.toggleFeedbackForm());
        document.getElementById('feedback-close').addEventListener('click', () => this.toggleFeedbackForm(false));

        // Rating buttons
        document.querySelectorAll('.rating-btn').forEach(btn => {
            btn.addEventListener('click', (e) => {
                document.querySelectorAll('.rating-btn').forEach(b => b.classList.remove('bg-blue-100', 'border-blue-500'));
                e.target.classList.add('bg-blue-100', 'border-blue-500');
                this.currentRating = e.target.dataset.rating;
            });
        });

        // Submit feedback
        document.getElementById('feedback-submit').addEventListener('click', () => this.submitFeedback());

        // Track clicks
        document.addEventListener('click', (e) => this.trackClick(e));

        // Track scroll depth
        window.addEventListener('scroll', () => this.trackScrollDepth());
    }

    toggleFeedbackForm(show = null) {
        this.feedbackOpen = show !== null ? show : !this.feedbackOpen;
        this.feedbackForm.classList.toggle('hidden', !this.feedbackOpen);

        if (this.feedbackOpen) {
            this.trackEvent('feedback_form_opened');
        }
    }

    trackClick(event) {
        // Ignore clicks on the feedback form itself
        if (event.target.closest('#feedback-form')) return;

        const target = event.target.closest('button, a, [data-track]') || event.target;
        const tagName = target.tagName.toLowerCase();
        const text = target.innerText.trim().substring(0, 50);
        const id = target.id || target.getAttribute('data-track-id') || '';

        this.clicks.push({
            timestamp: new Date().toISOString(),
            x: event.clientX,
            y: event.clientY,
            element: {
                tag: tagName,
                id,
                className: target.className,
                text: text,
                href: target.href || ''
            },
            page: window.location.pathname
        });

        // Log every 5th click to reduce noise
        if (this.clicks.length % 5 === 0) {
            this.saveSessionData();
        }
    }

    trackScrollDepth() {
        const scrollPosition = window.scrollY;
        const pageHeight = document.documentElement.scrollHeight - window.innerHeight;
        const scrollPercentage = Math.round((scrollPosition / pageHeight) * 100);

        if (scrollPercentage > this.scrollDepth) {
            this.scrollDepth = scrollPercentage;
            // Update session data with new scroll depth
            this.saveSessionData();
        }
    }

    startSession() {
        this.trackEvent('session_started');

        // Save session data when user leaves the page
        window.addEventListener('beforeunload', () => this.saveSessionData());

        // Auto-save every 30 seconds
        this.autoSaveInterval = setInterval(() => {
            this.saveSessionData();
        }, 30000);
    }

    trackEvent(eventName, data = {}) {
        const eventData = {
            sessionId: this.sessionId,
            event: eventName,
            timestamp: new Date().toISOString(),
            page: window.location.pathname,
            ...data
        };

        // In a real app, you would send this to your backend
        console.log('Event:', eventData);
        this.sendToAnalytics(eventData);
    }

    async submitFeedback() {
        const feedbackText = document.getElementById('feedback-text').value;
        const rating = this.currentRating;

        if (!feedbackText && !rating) {
            alert('Please provide feedback or a rating');
            return;
        }

        const feedbackData = {
            sessionId: this.sessionId,
            timestamp: new Date().toISOString(),
            rating,
            feedback: feedbackText,
            page: window.location.pathname,
            userAgent: navigator.userAgent,
            screenSize: `${window.innerWidth}x${window.innerHeight}`
        };

        try {
            // In a real app, you would send this to your backend
            console.log('Feedback submitted:', feedbackData);
            await this.sendToAnalytics(feedbackData, '/api/feedback');

            // Show success message
            alert('Thank you for your feedback!');
            document.getElementById('feedback-text').value = '';
            this.toggleFeedbackForm(false);

        } catch (error) {
            console.error('Error submitting feedback:', error);
            alert('There was an error submitting your feedback. Please try again.');
        }
    }

    async saveSessionData() {
        const sessionData = {
            sessionId: this.sessionId,
            timestamp: new Date().toISOString(),
            page: window.location.pathname,
            scrollDepth: this.scrollDepth,
            timeOnPage: Math.floor((Date.now() - this.sessionStartTime) / 1000),
            clicks: this.clicks,
            userAgent: navigator.userAgent,
            screenSize: `${window.innerWidth}x${window.innerHeight}`
        };

        // In a real app, you would send this to your backend
        console.log('Saving session data:', sessionData);
        await this.sendToAnalytics(sessionData, '/api/session');
    }

    async sendToAnalytics(data, endpoint = '/api/analytics') {
        // In a real implementation, you would send this to your backend
        // For now, we'll just log it to the console
        console.log('Analytics event:', { endpoint, data });

        // Example fetch implementation (commented out for now)
        /*
        try {
            await fetch(endpoint, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(data)
            });
        } catch (error) {
            console.error('Error sending analytics:', error);
        }
        */
    }
}

// Initialize the feedback system when the page loads
window.addEventListener('DOMContentLoaded', () => {
    window.feedbackSystem = new FeedbackSystem();
});
