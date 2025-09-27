// Global variables
let currentStudentId = null;
let currentMentorId = null;
let currentThreadId = null;
const API_BASE_URL = 'http://localhost:8000';

// DOM Content Loaded
document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
});

// Initialize the application
function initializeApp() {
    setupNavigation();
    setupForms();
    setupChat();
    checkApiHealth();

    // Show home section by default
    showSection('home');
}

// Navigation functionality
function setupNavigation() {
    const navLinks = document.querySelectorAll('.nav-link');
    const hamburger = document.querySelector('.hamburger');
    const navMenu = document.querySelector('.nav-menu');

    // Mobile menu toggle
    if (hamburger) {
        hamburger.addEventListener('click', () => {
            navMenu.classList.toggle('active');
        });
    }

    // Close mobile menu when clicking outside
    document.addEventListener('click', (e) => {
        if (!e.target.closest('.nav-container')) {
            navMenu.classList.remove('active');
        }
    });
}

function showSection(sectionId) {
    // Hide all sections
    const sections = document.querySelectorAll('.section');
    sections.forEach(section => {
        section.classList.remove('active');
    });

    // Show target section
    const targetSection = document.getElementById(sectionId);
    if (targetSection) {
        targetSection.classList.add('active');
        targetSection.classList.add('fade-in');
    }

    // Update navigation
    const navLinks = document.querySelectorAll('.nav-link');
    navLinks.forEach(link => {
        link.classList.remove('active');
        if (link.getAttribute('href') === `#${sectionId}`) {
            link.classList.add('active');
        }
    });

    // Close mobile menu
    const navMenu = document.querySelector('.nav-menu');
    navMenu.classList.remove('active');
}

// Setup all forms
function setupForms() {
    setupStudentForms();
    setupMentorForms();
}

// Student form handlers
function setupStudentForms() {
    const studentRegForm = document.getElementById('studentRegForm');
    const studentQAForm = document.getElementById('studentQAForm');
    const findMatchesBtn = document.getElementById('findMatchesBtn');

    if (studentRegForm) {
        studentRegForm.addEventListener('submit', handleStudentRegistration);
    }

    if (studentQAForm) {
        studentQAForm.addEventListener('submit', handleStudentQA);
    }

    if (findMatchesBtn) {
        findMatchesBtn.addEventListener('click', handleFindMatches);
    }
}

// Mentor form handlers
function setupMentorForms() {
    const mentorRegForm = document.getElementById('mentorRegForm');
    const mentorQAForm = document.getElementById('mentorQAForm');

    if (mentorRegForm) {
        mentorRegForm.addEventListener('submit', handleMentorRegistration);
    }

    if (mentorQAForm) {
        mentorQAForm.addEventListener('submit', handleMentorQA);
    }
}

// Student registration handler
async function handleStudentRegistration(e) {
    e.preventDefault();
    showLoading(true);

    const formData = new FormData(e.target);
    const studentData = {
        name: formData.get('name'),
        age: parseInt(formData.get('age')),
        college: formData.get('college'),
        year: formData.get('year'),
        degree: formData.get('degree')
    };

    try {
        const response = await fetch(`${API_BASE_URL}/student/register`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(studentData)
        });

        const result = await response.json();

        if (response.ok) {
            currentStudentId = result.student_id;
            document.getElementById('studentIdHidden').value = currentStudentId;

            showNotification('Student registered successfully!', 'success');

            // Show Q&A form
            document.getElementById('studentQACard').style.display = 'block';

            // Scroll to Q&A form
            document.getElementById('studentQACard').scrollIntoView({ 
                behavior: 'smooth' 
            });

        } else {
            showNotification('Registration failed: ' + (result.detail || 'Unknown error'), 'error');
        }
    } catch (error) {
        showNotification('Network error: ' + error.message, 'error');
    } finally {
        showLoading(false);
    }
}

// Student Q&A handler
async function handleStudentQA(e) {
    e.preventDefault();
    showLoading(true);

    const formData = new FormData(e.target);
    const qaData = {
        student_id: parseInt(formData.get('student_id')),
        skills: formData.get('skills'),
        problems: formData.get('problems'),
        interests: formData.get('interests'),
        journey: formData.get('journey'),
        family_status: formData.get('family_status') || '',
        course_guidance: formData.get('course_guidance') || ''
    };

    try {
        const response = await fetch(`${API_BASE_URL}/student/submit`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(qaData)
        });

        const result = await response.json();

        if (response.ok) {
            showNotification('Profile completed successfully!', 'success');

            // Show find matches card
            document.getElementById('findMatchesCard').style.display = 'block';

            // Scroll to find matches
            document.getElementById('findMatchesCard').scrollIntoView({ 
                behavior: 'smooth' 
            });

        } else {
            showNotification('Failed to submit profile: ' + (result.detail || 'Unknown error'), 'error');
        }
    } catch (error) {
        showNotification('Network error: ' + error.message, 'error');
    } finally {
        showLoading(false);
    }
}

// Find matches handler
async function handleFindMatches() {
    if (!currentStudentId) {
        showNotification('Please complete student registration first', 'warning');
        return;
    }

    showLoading(true);

    try {
        const response = await fetch(`${API_BASE_URL}/student/match?student_id=${currentStudentId}`, {
            method: 'POST'
        });

        const matches = await response.json();

        if (response.ok) {
            displayMatches(matches);
            showNotification(`Found ${matches.length} potential mentors!`, 'success');

            // Switch to matches section
            showSection('matches');

        } else {
            showNotification('Failed to find matches: ' + (matches.detail || 'Unknown error'), 'error');
        }
    } catch (error) {
        showNotification('Network error: ' + error.message, 'error');
    } finally {
        showLoading(false);
    }
}

// Mentor registration handler
async function handleMentorRegistration(e) {
    e.preventDefault();
    showLoading(true);

    const formData = new FormData(e.target);
    const mentorData = {
        name: formData.get('name'),
        college: formData.get('college'),
        year: formData.get('year'),
        degree: formData.get('degree')
    };

    try {
        const response = await fetch(`${API_BASE_URL}/mentor/register`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(mentorData)
        });

        const result = await response.json();

        if (response.ok) {
            currentMentorId = result.mentor_id;
            document.getElementById('mentorIdHidden').value = currentMentorId;

            showNotification('Mentor registered successfully!', 'success');

            // Show Q&A form
            document.getElementById('mentorQACard').style.display = 'block';

            // Scroll to Q&A form
            document.getElementById('mentorQACard').scrollIntoView({ 
                behavior: 'smooth' 
            });

        } else {
            showNotification('Registration failed: ' + (result.detail || 'Unknown error'), 'error');
        }
    } catch (error) {
        showNotification('Network error: ' + error.message, 'error');
    } finally {
        showLoading(false);
    }
}

// Mentor Q&A handler
async function handleMentorQA(e) {
    e.preventDefault();
    showLoading(true);

    const formData = new FormData(e.target);
    const qaData = {
        mentor_id: parseInt(formData.get('mentor_id')),
        skills: formData.get('skills'),
        guidance: formData.get('guidance'),
        interests: formData.get('interests'),
        journey: formData.get('journey')
    };

    try {
        const response = await fetch(`${API_BASE_URL}/mentor/submit`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(qaData)
        });

        const result = await response.json();

        if (response.ok) {
            showNotification('Mentor profile completed successfully!', 'success');
            showNotification('You can now help students by providing guidance through our chat system.', 'success');
        } else {
            showNotification('Failed to complete profile: ' + (result.detail || 'Unknown error'), 'error');
        }
    } catch (error) {
        showNotification('Network error: ' + error.message, 'error');
    } finally {
        showLoading(false);
    }
}

// Chat functionality
function setupChat() {
    const startChatBtn = document.getElementById('startChatBtn');
    const sendMessageBtn = document.getElementById('sendMessageBtn');
    const chatInput = document.getElementById('chatInput');

    if (startChatBtn) {
        startChatBtn.addEventListener('click', startChatSession);
    }

    if (sendMessageBtn) {
        sendMessageBtn.addEventListener('click', sendChatMessage);
    }

    if (chatInput) {
        chatInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                sendChatMessage();
            }
        });
    }
}

// Start chat session
async function startChatSession() {
    if (!currentStudentId) {
        // Use a default student ID for demo purposes
        currentStudentId = 1;
    }

    showLoading(true);

    try {
        const response = await fetch(`${API_BASE_URL}/chat/start?student_id=${currentStudentId}`, {
            method: 'POST'
        });

        const result = await response.json();

        if (response.ok) {
            currentThreadId = result.thread_id;

            // Enable chat input
            const chatInput = document.getElementById('chatInput');
            const sendMessageBtn = document.getElementById('sendMessageBtn');
            const chatInputContainer = document.getElementById('chatInputContainer');

            chatInput.disabled = false;
            sendMessageBtn.disabled = false;
            chatInputContainer.style.display = 'block';

            // Clear welcome message and show first message
            const chatMessages = document.getElementById('chatMessages');
            chatMessages.innerHTML = '';

            addChatMessage('assistant', 'Hello! I\'m your AI mentor assistant. How can I help you today? Feel free to ask about career guidance, study tips, skill development, or any academic questions you have!');

            showNotification('Chat session started successfully!', 'success');

            // Focus on input
            chatInput.focus();

        } else {
            showNotification('Failed to start chat: ' + (result.detail || 'Unknown error'), 'error');
        }
    } catch (error) {
        showNotification('Network error: ' + error.message, 'error');
    } finally {
        showLoading(false);
    }
}

// Send chat message
async function sendChatMessage() {
    const chatInput = document.getElementById('chatInput');
    const message = chatInput.value.trim();

    if (!message || !currentThreadId) {
        return;
    }

    // Add user message
    addChatMessage('user', message);
    chatInput.value = '';

    // Disable input while streaming
    chatInput.disabled = true;
    document.getElementById('sendMessageBtn').disabled = true;

    try {
        const chatMessages = document.getElementById('chatMessages');
        const messageDiv = document.createElement('div');
        messageDiv.className = `message assistant`;

        const messageContent = document.createElement('div');
        messageContent.textContent = ""; // start empty
        messageDiv.appendChild(messageContent);

        chatMessages.appendChild(messageDiv);
        chatMessages.scrollTop = chatMessages.scrollHeight;

        // Open SSE connection
        const evtSource = new EventSource(
            `${API_BASE_URL}/chat/continue/${currentThreadId}?message=${encodeURIComponent(message)}`
        );

        evtSource.onmessage = (event) => {
            messageContent.textContent += event.data; // stream tokens
            chatMessages.scrollTop = chatMessages.scrollHeight;
        };

        evtSource.onerror = () => {
            evtSource.close();
            chatInput.disabled = false;
            document.getElementById('sendMessageBtn').disabled = false;
            chatInput.focus();
        };

        evtSource.onopen = () => {
            console.log("SSE connection opened");
        };

    } catch (error) {
        addChatMessage('assistant', 'Sorry, streaming failed.');
        showNotification('Network error: ' + error.message, 'error');
    }
}

// Add message to chat
function addChatMessage(role, content) {
    const chatMessages = document.getElementById('chatMessages');
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${role}`;

    const messageContent = document.createElement('div');
    messageContent.textContent = content;

    const messageTime = document.createElement('div');
    messageTime.className = 'message-time';
    messageTime.textContent = new Date().toLocaleTimeString();

    messageDiv.appendChild(messageContent);
    messageDiv.appendChild(messageTime);

    chatMessages.appendChild(messageDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

// Display matches
function displayMatches(matches) {
    const matchesContainer = document.getElementById('matchesContainer');

    if (matches.length === 0) {
        matchesContainer.innerHTML = `
            <div class="no-matches">
                <i class="fas fa-search"></i>
                <h3>No matches found</h3>
                <p>We couldn\'t find any mentors matching your profile right now. Try completing more mentor profiles or check back later!</p>
                <button class="btn btn-primary" onclick="showSection('mentor')">
                    <i class="fas fa-user-tie"></i> Become a Mentor
                </button>
            </div>
        `;
        return;
    }

    let matchesHtml = '<div class="matches-grid">';

    matches.forEach(match => {
        const scorePercentage = Math.round(match.similarity_score * 100);
        matchesHtml += `
            <div class="match-card fade-in">
                <div class="match-header">
                    <div class="match-name">
                        <i class="fas fa-user-tie"></i>
                        ${match.mentor_name}
                    </div>
                    <div class="match-score">
                        ${scorePercentage}% Match
                    </div>
                </div>
                <div class="match-criteria">
                    ${match.matched_criteria.map(criteria => 
                        `<span class="criteria-tag">${criteria}</span>`
                    ).join('')}
                </div>
                <div class="match-actions" style="margin-top: 1rem;">
                    <button class="btn btn-primary" onclick="connectWithMentor(${match.mentor_id}, '${match.mentor_name}')">
                        <i class="fas fa-comments"></i> Connect
                    </button>
                </div>
            </div>
        `;
    });

    matchesHtml += '</div>';
    matchesContainer.innerHTML = matchesHtml;
}

// Connect with mentor (placeholder function)
function connectWithMentor(mentorId, mentorName) {
    showNotification(`Connection request sent to ${mentorName}!`, 'success');
    showNotification('In a real implementation, this would send a notification to the mentor.', 'info');
}

// Utility functions
function showLoading(show) {
    const loadingOverlay = document.getElementById('loadingOverlay');
    if (loadingOverlay) {
        loadingOverlay.style.display = show ? 'flex' : 'none';
    }
}

function showNotification(message, type = 'info') {
    const notifications = document.getElementById('notifications');
    if (!notifications) return;

    const notification = document.createElement('div');
    notification.className = `notification ${type}`;

    let icon = 'fas fa-info-circle';
    if (type === 'success') icon = 'fas fa-check-circle';
    else if (type === 'error') icon = 'fas fa-exclamation-circle';
    else if (type === 'warning') icon = 'fas fa-exclamation-triangle';

    notification.innerHTML = `
        <i class="${icon}"></i>
        <span>${message}</span>
    `;

    notifications.appendChild(notification);

    // Auto remove after 5 seconds
    setTimeout(() => {
        if (notification.parentElement) {
            notification.parentElement.removeChild(notification);
        }
    }, 5000);

    // Click to remove
    notification.addEventListener('click', () => {
        if (notification.parentElement) {
            notification.parentElement.removeChild(notification);
        }
    });
}

// Check API health
async function checkApiHealth() {
    try {
        const response = await fetch(`${API_BASE_URL}/health`);
        const result = await response.json();

        if (response.ok) {
            console.log('API Health:', result);
        } else {
            showNotification('API connection issues detected', 'warning');
        }
    } catch (error) {
        showNotification('Unable to connect to API server. Please make sure the backend is running.', 'error');
        console.error('API Health check failed:', error);
    }
}

// Smooth scroll for internal links
document.addEventListener('click', function(e) {
    if (e.target.tagName === 'A' && e.target.getAttribute('href').startsWith('#')) {
        e.preventDefault();
        const targetId = e.target.getAttribute('href').substring(1);
        showSection(targetId);
    }
});

// Handle browser back/forward buttons
window.addEventListener('popstate', function(e) {
    const hash = location.hash.substring(1) || 'home';
    showSection(hash);
});

// Set initial URL hash
if (!location.hash) {
    location.hash = '#home';
}

// Export functions for global access
window.showSection = showSection;
window.connectWithMentor = connectWithMentor;

// Debug mode - expose variables for testing
if (window.location.hostname === 'localhost') {
    window.debugMode = {
        currentStudentId,
        currentMentorId,
        currentThreadId,
        API_BASE_URL
    };
}

console.log('🚀 Student-Mentor Matching Platform initialized!');
console.log('💡 Debug mode available in localStorage for development');
