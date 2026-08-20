/**
 * Campus Service Feedback System (PS-18)
 * Student Feedback Portal & Anonymous Tracking Logic
 */

let currentStarRating = 5;
let currentAspects = {
    cleanliness: 5,
    speed: 5,
    staff: 5,
    accessibility: 5
};

const RATING_LABELS = {
    1: '1 - Poor (Critical Issue)',
    2: '2 - Fair (Needs Improvement)',
    3: '3 - Good (Satisfactory)',
    4: '4 - Very Good (Above Average)',
    5: '5 - Excellent (Outstanding)'
};

/**
 * Load and display campus services catalog (FR-001, FR-006)
 */
async function loadServices() {
    const grid = document.getElementById('services-grid');
    if (!grid) return;

    try {
        const response = await fetch('/api/services');
        const result = await response.json();

        if (result.success) {
            appState.services = result.data;
            renderServicesList(appState.services);
            populateAdminServiceFilter(appState.services);
        } else {
            grid.innerHTML = `<div class="error-state"><p>${escapeHtml(result.error || 'Failed to load services')}</p></div>`;
        }
    } catch (error) {
        console.error('Error fetching campus services:', error);
        grid.innerHTML = `<div class="error-state"><p>Could not connect to campus server. Please try again.</p></div>`;
    }
}

/**
 * Render services into cards grid
 */
function renderServicesList(services) {
    const grid = document.getElementById('services-grid');
    if (!grid) return;

    if (services.length === 0) {
        grid.innerHTML = `<div class="empty-state" style="grid-column: 1/-1; text-align: center; padding: 3rem 1rem; color: var(--text-muted);">
            <i class="fa-solid fa-folder-open" style="font-size: 2.5rem; margin-bottom: 0.75rem; display: block;"></i>
            <h3>No Campus Services Found</h3>
            <p>Try clearing your search query or choosing another category.</p>
        </div>`;
        return;
    }

    grid.innerHTML = services.map(service => {
        const rating = Number(service.average_rating) || 0;
        const reviewCount = service.total_reviews || 0;

        return `
        <article class="service-card" tabindex="0" aria-label="${escapeHtml(service.name)}">
            <div class="service-card-top">
                <div class="service-icon-box">
                    <i class="fa-solid ${escapeHtml(service.icon || 'fa-building')}"></i>
                </div>
                <div class="service-rating-badge" title="Calculated average rating based on ${reviewCount} student submissions">
                    <i class="fa-solid fa-star"></i>
                    <span>${rating > 0 ? rating.toFixed(1) : 'New'}</span>
                </div>
            </div>

            <div class="service-card-body">
                <span class="service-meta-category">${escapeHtml(service.category)}</span>
                <h3>${escapeHtml(service.name)}</h3>
                <p class="service-desc">${escapeHtml(service.description)}</p>

                <div class="service-info-list">
                    <div class="service-info-item">
                        <i class="fa-solid fa-location-dot"></i>
                        <span>${escapeHtml(service.location || 'Campus Wide')}</span>
                    </div>
                    <div class="service-info-item">
                        <i class="fa-solid fa-clock"></i>
                        <span>${escapeHtml(service.operating_hours || 'Regular Hours')}</span>
                    </div>
                </div>
            </div>

            <div class="service-card-footer">
                <span class="review-count-label">
                    <i class="fa-solid fa-message"></i> ${reviewCount} ${reviewCount === 1 ? 'review' : 'reviews'}
                </span>
                <button class="btn btn-sm btn-primary" onclick="openFeedbackModal(${service.id})" aria-label="Rate ${escapeHtml(service.name)}">
                    <i class="fa-solid fa-star"></i> Rate Service
                </button>
            </div>
        </article>
        `;
    }).join('');
}

/**
 * Filter services by search text
 */
function filterServicesCatalog() {
    const query = (document.getElementById('service-search-input')?.value || '').toLowerCase().trim();
    if (!query) {
        renderServicesList(appState.services);
        return;
    }
    const filtered = appState.services.filter(s => 
        s.name.toLowerCase().includes(query) ||
        s.category.toLowerCase().includes(query) ||
        s.description.toLowerCase().includes(query) ||
        (s.location && s.location.toLowerCase().includes(query))
    );
    renderServicesList(filtered);
}

/**
 * Filter services by category pill
 */
function filterServicesByCategory(category) {
    document.querySelectorAll('.cat-pill').forEach(pill => pill.classList.remove('active'));
    if (event && event.target) {
        event.target.classList.add('active');
    }

    if (category === 'all') {
        renderServicesList(appState.services);
    } else {
        const filtered = appState.services.filter(s => s.category === category);
        renderServicesList(filtered);
    }
}

/**
 * Open Feedback Submission Modal
 */
function openFeedbackModal(serviceId) {
    const service = appState.services.find(s => s.id === serviceId);
    if (!service) return;

    appState.selectedServiceForFeedback = service;

    document.getElementById('modal-service-id').value = service.id;
    document.getElementById('modal-service-title').innerText = `Rate ${service.name}`;
    document.getElementById('modal-service-category').innerText = `${service.category} • ${service.location || 'Campus'}`;
    
    const iconContainer = document.getElementById('modal-service-icon');
    if (iconContainer) {
        iconContainer.innerHTML = `<i class="fa-solid ${escapeHtml(service.icon || 'fa-building')}"></i>`;
    }

    // Reset fields
    setStarRating(5);
    ['cleanliness', 'speed', 'staff', 'accessibility'].forEach(asp => setAspectRating(asp, 5));
    document.getElementById('feedback-category-tag').value = 'General';
    document.getElementById('feedback-comments').value = '';
    updateCharCount();

    const modal = document.getElementById('feedback-modal');
    if (modal) {
        modal.classList.remove('hidden');
        document.body.style.overflow = 'hidden';
    }
}

/**
 * Close Feedback Modal
 */
function closeFeedbackModal() {
    const modal = document.getElementById('feedback-modal');
    if (modal) {
        modal.classList.add('hidden');
        document.body.style.overflow = 'auto';
    }
}

/**
 * Set Star Rating Widget (FR-002)
 */
function setStarRating(val) {
    currentStarRating = Math.max(1, Math.min(5, val));
    const buttons = document.querySelectorAll('#star-rating-stars .star-btn');
    buttons.forEach(btn => {
        const btnVal = parseInt(btn.getAttribute('data-value'), 10);
        if (btnVal <= currentStarRating) {
            btn.classList.add('active');
            btn.innerHTML = '<i class="fa-solid fa-star"></i>';
        } else {
            btn.classList.remove('active');
            btn.innerHTML = '<i class="fa-regular fa-star"></i>';
        }
    });

    const label = document.getElementById('star-rating-label');
    if (label) {
        label.innerText = RATING_LABELS[currentStarRating] || `${currentStarRating} Stars`;
        if (currentStarRating <= 2) {
            label.style.color = 'var(--danger)';
        } else if (currentStarRating === 3) {
            label.style.color = 'var(--warning)';
        } else {
            label.style.color = 'var(--gold-dark)';
        }
    }
}

/**
 * Set Aspect Rating Mini Stars
 */
function setAspectRating(aspectName, val) {
    currentAspects[aspectName] = Math.max(1, Math.min(5, val));
    const container = document.querySelector(`.mini-stars[data-aspect="${aspectName}"]`);
    if (!container) return;

    const stars = container.querySelectorAll('.mini-star');
    stars.forEach((star, idx) => {
        if (idx < val) {
            star.classList.add('active');
        } else {
            star.classList.remove('active');
        }
    });
}

/**
 * Update comments character counter
 */
function updateCharCount() {
    const textarea = document.getElementById('feedback-comments');
    const counter = document.getElementById('comment-char-count');
    if (textarea && counter) {
        counter.innerText = textarea.value.length;
    }
}

/**
 * Handle Feedback Submission (FR-002, FR-003, FR-004)
 */
async function handleFeedbackSubmission(e) {
    e.preventDefault();

    const submitBtn = document.getElementById('btn-submit-feedback');
    const serviceId = parseInt(document.getElementById('modal-service-id').value, 10);
    const comments = document.getElementById('feedback-comments').value.trim();
    const categoryTag = document.getElementById('feedback-category-tag').value;

    if (!serviceId) {
        showToast('Please choose a valid campus service.', 'error');
        return;
    }

    const payload = {
        service_id: serviceId,
        rating: currentStarRating,
        aspect_cleanliness: currentAspects.cleanliness,
        aspect_speed: currentAspects.speed,
        aspect_staff: currentAspects.staff,
        aspect_accessibility: currentAspects.accessibility,
        category_tag: categoryTag,
        comments: comments || null
    };

    try {
        if (submitBtn) {
            submitBtn.disabled = true;
            submitBtn.innerHTML = '<i class="fa-solid fa-circle-notch fa-spin"></i> Submitting...';
        }

        const response = await fetch('/api/feedback', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });

        const result = await response.json();

        if (response.ok && result.success) {
            closeFeedbackModal();
            
            // Show Success Modal with Tracking Token
            const trackingCodeEl = document.getElementById('success-tracking-code');
            if (trackingCodeEl) {
                trackingCodeEl.innerText = result.data.tracking_code;
            }
            const successModal = document.getElementById('success-modal');
            if (successModal) {
                successModal.classList.remove('hidden');
            }
            
            showToast('Feedback submitted anonymously! Thank you.', 'success');
            // Refresh service catalog to reflect updated ratings
            loadServices();
        } else {
            showToast(result.error || 'Failed to submit feedback', 'error');
        }
    } catch (err) {
        console.error('Error submitting feedback:', err);
        showToast('Network error while submitting feedback. Please try again.', 'error');
    } finally {
        if (submitBtn) {
            submitBtn.disabled = false;
            submitBtn.innerHTML = '<i class="fa-solid fa-paper-plane"></i> Submit Anonymous Feedback';
        }
    }
}

/**
 * Close Success Modal
 */
function closeSuccessModal() {
    const successModal = document.getElementById('success-modal');
    if (successModal) {
        successModal.classList.add('hidden');
        document.body.style.overflow = 'auto';
    }
}

/**
 * Handle Anonymous Tracking Code Lookup
 */
async function handleTrackFeedback(e) {
    e.preventDefault();
    const input = document.getElementById('track-code-input');
    const container = document.getElementById('track-result-container');
    if (!input || !container) return;

    const code = input.value.trim().toUpperCase();
    if (!code) return;

    try {
        container.innerHTML = `<div style="text-align:center; padding:2rem;"><i class="fa-solid fa-circle-notch fa-spin"></i> Checking tracking record...</div>`;
        container.classList.remove('hidden');

        const response = await fetch(`/api/feedback/track/${encodeURIComponent(code)}`);
        const result = await response.json();

        if (response.ok && result.success) {
            const item = result.data;
            const statusClass = `status-${(item.status || 'New').toLowerCase().replace(/\s+/g, '-')}`;
            
            let responsesHtml = '';
            if (item.responses && item.responses.length > 0) {
                responsesHtml = item.responses.map(resp => `
                    <div class="response-bubble">
                        <div class="response-author">
                            <span><i class="fa-solid fa-user-shield"></i> ${escapeHtml(resp.responder_name)} (${escapeHtml(resp.responder_role)})</span>
                            <span>${escapeHtml(resp.created_at)}</span>
                        </div>
                        <p style="font-size:0.875rem; color:var(--text-primary); margin:0;">${escapeHtml(resp.message)}</p>
                    </div>
                `).join('');
            } else {
                responsesHtml = `
                    <div style="background:#f8fafc; border:1px dashed var(--border-color); border-radius:var(--radius-md); padding:1rem; text-align:center; color:var(--text-muted); font-size:0.85rem;">
                        <i class="fa-regular fa-clock" style="margin-right:0.35rem;"></i> A service manager has not posted a public response yet. Status is currently <strong>${escapeHtml(item.status)}</strong>.
                    </div>
                `;
            }

            container.innerHTML = `
                <div class="track-feedback-summary">
                    <div style="display:flex; justify-content:space-between; align-items:flex-start; margin-bottom:0.75rem;">
                        <div>
                            <h3 style="font-size:1.1rem; font-weight:700; margin-bottom:0.25rem;">
                                <i class="fa-solid ${escapeHtml(item.service_icon || 'fa-building')}"></i> ${escapeHtml(item.service_name)}
                            </h3>
                            <span style="font-size:0.75rem; color:var(--text-muted);">Submitted on ${escapeHtml(item.created_at)} • Tag: <strong>${escapeHtml(item.category_tag || 'General')}</strong></span>
                        </div>
                        <span class="badge-status ${statusClass}">${escapeHtml(item.status)}</span>
                    </div>

                    <div style="display:flex; align-items:center; gap:0.5rem; margin-bottom:0.75rem;">
                        <div class="feedback-stars-box">${renderStars(item.rating)}</div>
                        <span style="font-weight:700; font-size:0.9rem;">${item.rating} / 5.0</span>
                    </div>

                    <div style="background:white; border:1px solid var(--border-color); border-radius:var(--radius-sm); padding:0.85rem; font-size:0.875rem; color:var(--text-secondary); margin-bottom:1rem;">
                        <strong>Your Comments:</strong><br>
                        ${escapeHtml(item.comments || 'No written comments provided.')}
                    </div>

                    <div class="track-response-thread">
                        <h4 style="font-size:0.95rem; font-weight:700; color:var(--text-primary); margin-bottom:0.5rem;">
                            <i class="fa-solid fa-comments"></i> Official Service Management Response
                        </h4>
                        ${responsesHtml}
                    </div>
                </div>
            `;
        } else {
            container.innerHTML = `
                <div style="background:var(--danger-light); border:1px solid var(--danger-border); border-radius:var(--radius-md); padding:1.25rem; text-align:center; color:var(--danger);">
                    <i class="fa-solid fa-circle-exclamation" style="font-size:1.5rem; margin-bottom:0.5rem; display:block;"></i>
                    <strong>Tracking Code Not Found</strong>
                    <p style="font-size:0.85rem; margin-top:0.25rem;">Please ensure you entered the exact 8-character tracking code (e.g., FB-XXXXXXXX).</p>
                </div>
            `;
        }
    } catch (err) {
        console.error('Error tracking feedback:', err);
        container.innerHTML = `<div class="error-state"><p>Error connecting to server. Please try again.</p></div>`;
    }
}
