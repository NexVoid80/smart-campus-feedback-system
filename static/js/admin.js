/**
 * Campus Service Feedback System (PS-18)
 * Administrator & Service Manager Dashboard Logic (FR-005, FR-006)
 */

let trendChartInstance = null;
let distributionChartInstance = null;
let serviceBarChartInstance = null;
let currentActiveFeedbackList = [];

/**
 * Populate Service dropdown in Admin filter bar
 */
function populateAdminServiceFilter(services) {
    const select = document.getElementById('filter-service');
    if (!select) return;

    const currentVal = select.value;
    select.innerHTML = '<option value="">All Services</option>' + 
        services.map(s => `<option value="${s.id}">${escapeHtml(s.name)}</option>`).join('');
    select.value = currentVal;
}

/**
 * Load all Admin Dashboard Data (Summary KPIs, Charts, Live Feed)
 */
async function loadAdminData() {
    const days = document.getElementById('admin-timeframe-select')?.value || '30';

    try {
        // Fetch Summary KPIs & Aspects
        const summaryPromise = fetch(`/api/analytics/summary?days=${days}`).then(r => r.json());
        // Fetch Trend Time-Series
        const trendsPromise = fetch(`/api/analytics/trends?days=${days}`).then(r => r.json());
        // Fetch Filtered Feedback Feed
        const feedPromise = fetchFilteredFeedbackData();

        const [summaryRes, trendsRes, feedRes] = await Promise.all([summaryPromise, trendsPromise, feedPromise]);

        if (summaryRes.success) {
            renderKPIs(summaryRes.data);
            renderDistributionChart(summaryRes.data.rating_distribution);
            renderServiceBarChart(summaryRes.data.services_performance);
            renderAspectSummary(summaryRes.data.aspect_averages);
        }

        if (trendsRes.success) {
            renderTrendChart(trendsRes.data);
        }

        if (feedRes && feedRes.success) {
            currentActiveFeedbackList = feedRes.data;
            renderFeedbackFeed(currentActiveFeedbackList);
        }
    } catch (err) {
        console.error('Error loading admin analytics dashboard:', err);
        showToast('Error loading dashboard data', 'error');
    }
}

/**
 * Render Top KPI Cards
 */
function renderKPIs(data) {
    document.getElementById('kpi-total-feedback').innerText = data.total_feedback || 0;
    
    const avgRating = Number(data.average_rating) || 0;
    document.getElementById('kpi-average-rating').innerText = avgRating.toFixed(2);
    document.getElementById('kpi-stars-render').innerHTML = renderStars(avgRating);

    document.getElementById('kpi-satisfaction-rate').innerText = `${data.satisfaction_rate || 0}%`;
    document.getElementById('kpi-resolution-rate').innerText = `${data.resolution_rate || 0}%`;
    document.getElementById('kpi-urgent-count').innerText = data.urgent_count || 0;
    
    const newBadge = document.getElementById('kpi-new-badge');
    if (newBadge) {
        newBadge.innerText = `${data.new_count || 0} New Unreviewed`;
    }

    const urgentNavPill = document.getElementById('urgent-badge-pill');
    if (urgentNavPill) {
        urgentNavPill.innerText = data.urgent_count || 0;
        if (data.urgent_count > 0) {
            urgentNavPill.classList.remove('hidden');
        } else {
            urgentNavPill.classList.add('hidden');
        }
    }
}

/**
 * Render Satisfaction Trend Over Time (Line Chart)
 */
function renderTrendChart(trends) {
    const ctx = document.getElementById('trendChart')?.getContext('2d');
    if (!ctx) return;

    const labels = trends.map(t => t.feedback_date);
    const ratings = trends.map(t => t.daily_avg_rating);
    const volumes = trends.map(t => t.volume);

    if (trendChartInstance) {
        trendChartInstance.destroy();
    }

    trendChartInstance = new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels.length > 0 ? labels : ['No Data'],
            datasets: [
                {
                    label: 'Daily Average Rating (1-5)',
                    data: ratings.length > 0 ? ratings : [0],
                    borderColor: '#2563eb',
                    backgroundColor: 'rgba(37, 99, 235, 0.1)',
                    borderWidth: 3,
                    tension: 0.35,
                    fill: true,
                    yAxisID: 'y',
                    pointRadius: 4,
                    pointBackgroundColor: '#2563eb'
                },
                {
                    label: 'Feedback Volume',
                    data: volumes.length > 0 ? volumes : [0],
                    borderColor: '#9333ea',
                    backgroundColor: 'rgba(147, 51, 234, 0.15)',
                    borderWidth: 2,
                    type: 'bar',
                    yAxisID: 'y1',
                    borderRadius: 4
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            interaction: {
                mode: 'index',
                intersect: false
            },
            plugins: {
                legend: {
                    position: 'top',
                    labels: { font: { family: 'Inter', weight: '600', size: 12 } }
                },
                tooltip: {
                    padding: 10,
                    boxPadding: 4
                }
            },
            scales: {
                y: {
                    type: 'linear',
                    display: true,
                    position: 'left',
                    min: 1,
                    max: 5,
                    title: { display: true, text: 'Rating (Stars)', font: { family: 'Inter' } },
                    grid: { color: '#f1f5f9' }
                },
                y1: {
                    type: 'linear',
                    display: true,
                    position: 'right',
                    min: 0,
                    grid: { drawOnChartArea: false },
                    title: { display: true, text: 'Submissions Count', font: { family: 'Inter' } }
                },
                x: {
                    grid: { color: '#f1f5f9' },
                    ticks: { font: { family: 'Inter', size: 11 } }
                }
            }
        }
    });
}

/**
 * Render Star Rating Distribution (Donut Chart)
 */
function renderDistributionChart(distribution) {
    const ctx = document.getElementById('distributionChart')?.getContext('2d');
    if (!ctx) return;

    const data = [
        distribution[5] || 0,
        distribution[4] || 0,
        distribution[3] || 0,
        distribution[2] || 0,
        distribution[1] || 0
    ];

    if (distributionChartInstance) {
        distributionChartInstance.destroy();
    }

    distributionChartInstance = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: ['5 Stars', '4 Stars', '3 Stars', '2 Stars', '1 Star'],
            datasets: [{
                data: data,
                backgroundColor: ['#16a34a', '#3b82f6', '#f59e0b', '#f97316', '#dc2626'],
                borderWidth: 2,
                borderColor: '#ffffff'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'right',
                    labels: { font: { family: 'Inter', weight: '500', size: 11 } }
                }
            },
            cutout: '65%'
        }
    });
}

/**
 * Render Service Comparison Bar Chart
 */
function renderServiceBarChart(servicesPerformance) {
    const ctx = document.getElementById('serviceBarChart')?.getContext('2d');
    if (!ctx) return;

    const labels = servicesPerformance.map(s => s.name.length > 18 ? s.name.substring(0, 18) + '...' : s.name);
    const ratings = servicesPerformance.map(s => s.avg_rating);

    if (serviceBarChartInstance) {
        serviceBarChartInstance.destroy();
    }

    serviceBarChartInstance = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                label: 'Average Rating',
                data: ratings,
                backgroundColor: ratings.map(r => r >= 4.0 ? '#16a34a' : (r >= 3.0 ? '#3b82f6' : (r >= 2.0 ? '#f59e0b' : '#dc2626'))),
                borderRadius: 6
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            indexAxis: 'y',
            plugins: {
                legend: { display: false }
            },
            scales: {
                x: {
                    min: 0,
                    max: 5,
                    grid: { color: '#f1f5f9' },
                    ticks: { stepSize: 1 }
                },
                y: {
                    grid: { display: false },
                    ticks: { font: { family: 'Inter', size: 11 } }
                }
            }
        }
    });
}

/**
 * Render Aspect Progress Items
 */
function renderAspectSummary(aspects) {
    const container = document.getElementById('aspect-summary-container');
    if (!container) return;

    const items = [
        { name: 'Cleanliness & Hygiene', icon: 'fa-sparkles', val: aspects.cleanliness || 0 },
        { name: 'Speed & Wait Time', icon: 'fa-stopwatch', val: aspects.speed || 0 },
        { name: 'Staff Courtesy & Helpfulness', icon: 'fa-hand-holding-heart', val: aspects.staff || 0 },
        { name: 'Accessibility & Inclusivity', icon: 'fa-wheelchair', val: aspects.accessibility || 0 }
    ];

    container.innerHTML = items.map(item => {
        const percentage = Math.min(100, Math.round((item.val / 5) * 100));
        return `
            <div class="aspect-metric-row">
                <div class="aspect-metric-header">
                    <span><i class="fa-solid ${item.icon}" style="color:var(--primary); margin-right:0.35rem;"></i> ${item.name}</span>
                    <strong style="color:var(--text-primary);">${item.val > 0 ? Number(item.val).toFixed(2) : '0.00'} / 5.0</strong>
                </div>
                <div class="aspect-progress-bar" title="${percentage}% satisfaction score">
                    <div class="aspect-progress-fill" style="width: ${percentage}%;"></div>
                </div>
            </div>
        `;
    }).join('');
}

/**
 * Fetch Filtered Feedback Data from API
 */
async function fetchFilteredFeedbackData() {
    const service_id = document.getElementById('filter-service')?.value || '';
    const rating = document.getElementById('filter-rating')?.value || '';
    const status = document.getElementById('filter-status')?.value || '';
    const sentiment = document.getElementById('filter-sentiment')?.value || '';
    const search = document.getElementById('filter-search')?.value || '';
    const is_urgent = appState.adminFilters.is_urgent || '';

    const params = new URLSearchParams();
    if (service_id) params.append('service_id', service_id);
    if (rating) params.append('rating', rating);
    if (status) params.append('status', status);
    if (sentiment) params.append('sentiment', sentiment);
    if (search) params.append('search', search);
    if (is_urgent) params.append('is_urgent', is_urgent);
    params.append('limit', '150');

    const res = await fetch(`/api/feedback?${params.toString()}`);
    return res.json();
}

/**
 * Apply filters to Live Feedback Stream
 */
async function applyFeedbackFilters() {
    try {
        const res = await fetchFilteredFeedbackData();
        if (res.success) {
            currentActiveFeedbackList = res.data;
            renderFeedbackFeed(currentActiveFeedbackList);
        }
    } catch (err) {
        console.error('Error applying filters:', err);
    }
}

/**
 * Reset all feedback filters
 */
function resetFeedbackFilters() {
    if (document.getElementById('filter-service')) document.getElementById('filter-service').value = '';
    if (document.getElementById('filter-rating')) document.getElementById('filter-rating').value = '';
    if (document.getElementById('filter-status')) document.getElementById('filter-status').value = '';
    if (document.getElementById('filter-sentiment')) document.getElementById('filter-sentiment').value = '';
    if (document.getElementById('filter-search')) document.getElementById('filter-search').value = '';
    appState.adminFilters.is_urgent = '';
    applyFeedbackFilters();
    showToast('Filters cleared', 'info');
}

/**
 * Filter solely by urgent records
 */
function filterByUrgentOnly() {
    appState.adminFilters.is_urgent = '1';
    if (document.getElementById('filter-rating')) document.getElementById('filter-rating').value = '';
    applyFeedbackFilters();
    showToast('Showing critical & urgent feedback only', 'info');
}

/**
 * Render Feedback Feed Cards
 */
function renderFeedbackFeed(feedbackList) {
    const container = document.getElementById('feedback-stream-container');
    if (!container) return;

    if (feedbackList.length === 0) {
        container.innerHTML = `
            <div style="text-align:center; padding:3rem 1rem; color:var(--text-muted); background:var(--bg-main); border-radius:var(--radius-md);">
                <i class="fa-solid fa-filter" style="font-size:2.5rem; margin-bottom:0.75rem; display:block; color:var(--text-light);"></i>
                <h4 style="font-size:1.1rem; font-weight:700; color:var(--text-primary);">No Feedback Matches Your Filter</h4>
                <p style="font-size:0.85rem; margin-top:0.25rem;">Try adjusting search terms or clearing selected filter criteria.</p>
            </div>
        `;
        return;
    }

    container.innerHTML = feedbackList.map(item => {
        const isUrgent = item.is_urgent === 1;
        const statusClass = `status-${(item.status || 'New').toLowerCase().replace(/\s+/g, '-')}`;
        const sentimentClass = `sentiment-${(item.sentiment || 'neutral').toLowerCase()}`;

        let aspectsPills = '';
        if (item.aspect_cleanliness || item.aspect_speed || item.aspect_staff || item.aspect_accessibility) {
            aspectsPills = `
                <div class="feedback-aspects-bar">
                    ${item.aspect_cleanliness ? `<span class="aspect-mini-badge">Cleanliness: <strong>${item.aspect_cleanliness}★</strong></span>` : ''}
                    ${item.aspect_speed ? `<span class="aspect-mini-badge">Speed: <strong>${item.aspect_speed}★</strong></span>` : ''}
                    ${item.aspect_staff ? `<span class="aspect-mini-badge">Staff: <strong>${item.aspect_staff}★</strong></span>` : ''}
                    ${item.aspect_accessibility ? `<span class="aspect-mini-badge">Access: <strong>${item.aspect_accessibility}★</strong></span>` : ''}
                </div>
            `;
        }

        let responseAlert = '';
        if (item.response_count > 0) {
            responseAlert = `
                <div class="feedback-response-alert">
                    <i class="fa-solid fa-circle-check"></i> ${item.response_count} Official Manager ${item.response_count === 1 ? 'Response' : 'Responses'} logged
                </div>
            `;
        }

        return `
            <div class="feedback-row-card ${isUrgent ? 'urgent-highlight' : ''}">
                <div class="feedback-row-top">
                    <div style="display:flex; align-items:center; gap:0.6rem; flex-wrap:wrap;">
                        <span class="feedback-service-tag">
                            <i class="fa-solid ${escapeHtml(item.service_icon || 'fa-building')}"></i>
                            ${escapeHtml(item.service_name)}
                        </span>
                        <span class="feedback-code-badge">${escapeHtml(item.tracking_code)}</span>
                        <span class="badge-sentiment ${sentimentClass}">${escapeHtml(item.sentiment || 'neutral')}</span>
                        ${isUrgent ? '<span class="badge-urgent-pill"><i class="fa-solid fa-triangle-exclamation"></i> URGENT</span>' : ''}
                    </div>

                    <div style="display:flex; align-items:center; gap:0.75rem;">
                        <div class="feedback-stars-box">
                            ${renderStars(item.rating)}
                            <span>(${item.rating}.0)</span>
                        </div>
                        <span class="badge-status ${statusClass}">${escapeHtml(item.status || 'New')}</span>
                    </div>
                </div>

                <p class="feedback-comment-text">
                    ${item.comments ? escapeHtml(item.comments) : '<em style="color:var(--text-light)">No text comment left with this rating.</em>'}
                </p>

                ${aspectsPills}
                ${responseAlert}

                <div class="feedback-footer">
                    <div>
                        <i class="fa-regular fa-clock"></i> ${escapeHtml(item.created_at)}
                        ${item.category_tag ? ` • Tag: <strong>${escapeHtml(item.category_tag)}</strong>` : ''}
                    </div>
                    <div style="display:flex; gap:0.5rem;">
                        <button class="btn btn-sm btn-secondary" onclick="openManagerModal(${item.id})">
                            <i class="fa-solid fa-reply"></i> Reply & Manage
                        </button>
                    </div>
                </div>
            </div>
        `;
    }).join('');
}

/**
 * Open Manager Response Modal
 */
async function openManagerModal(feedbackId) {
    try {
        const res = await fetch(`/api/feedback/${feedbackId}`);
        const result = await res.json();
        if (!result.success) {
            showToast('Could not load feedback details', 'error');
            return;
        }

        const item = result.data;
        document.getElementById('manager-feedback-id').value = item.id;
        document.getElementById('manager-modal-subtitle').innerText = `Tracking Code: ${item.tracking_code} • ${item.service_name}`;
        document.getElementById('manager-status-select').value = item.status || 'New';
        document.getElementById('manager-response-text').value = '';
        document.getElementById('manager-admin-notes').value = item.admin_notes || '';

        const summaryBox = document.getElementById('manager-feedback-summary');
        if (summaryBox) {
            let responsesHistory = '';
            if (item.responses && item.responses.length > 0) {
                responsesHistory = `
                    <div style="margin-top:0.75rem; padding-top:0.75rem; border-top:1px dashed var(--border-color);">
                        <strong style="font-size:0.8rem; color:var(--text-muted); display:block; margin-bottom:0.35rem;">Previous Responses:</strong>
                        ${item.responses.map(r => `
                            <div style="background:white; border-radius:var(--radius-sm); padding:0.5rem 0.75rem; font-size:0.8rem; margin-bottom:0.35rem; border:1px solid var(--border-color);">
                                <strong>${escapeHtml(r.responder_name)}:</strong> ${escapeHtml(r.message)}
                            </div>
                        `).join('')}
                    </div>
                `;
            }

            summaryBox.innerHTML = `
                <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:0.5rem;">
                    <strong>Student Rating: ${item.rating} / 5.0</strong>
                    <span>${escapeHtml(item.created_at)}</span>
                </div>
                <p style="font-size:0.875rem; color:var(--text-secondary); line-height:1.4;">
                    "${escapeHtml(item.comments || 'No comment provided')}"
                </p>
                ${responsesHistory}
            `;
        }

        const modal = document.getElementById('manager-modal');
        if (modal) {
            modal.classList.remove('hidden');
            document.body.style.overflow = 'hidden';
        }
    } catch (err) {
        console.error('Error opening manager modal:', err);
    }
}

/**
 * Close Manager Modal
 */
function closeManagerModal() {
    const modal = document.getElementById('manager-modal');
    if (modal) {
        modal.classList.add('hidden');
        document.body.style.overflow = 'auto';
    }
}

/**
 * Handle Service Manager Response Submission
 */
async function handleManagerResponse(e) {
    e.preventDefault();

    const feedbackId = document.getElementById('manager-feedback-id')?.value;
    const status = document.getElementById('manager-status-select')?.value;
    const responderName = document.getElementById('manager-responder-name')?.value.trim();
    const message = document.getElementById('manager-response-text')?.value.trim();
    const adminNotes = document.getElementById('manager-admin-notes')?.value.trim();

    if (!feedbackId || !message) {
        showToast('Please enter a response message.', 'error');
        return;
    }

    try {
        // Record response
        const respResult = await fetch(`/api/feedback/${feedbackId}/respond`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                responder_name: responderName,
                responder_role: 'Service Manager',
                message: message,
                status: status
            })
        });

        // Update status and internal admin notes
        await fetch(`/api/feedback/${feedbackId}/status`, {
            method: 'PATCH',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                status: status,
                admin_notes: adminNotes
            })
        });

        closeManagerModal();
        showToast('Response successfully recorded and status updated!', 'success');
        loadAdminData();
    } catch (err) {
        console.error('Error recording manager response:', err);
        showToast('Error saving response', 'error');
    }
}

/**
 * Export filtered dataset to CSV or JSON
 */
function exportData(format) {
    const service_id = document.getElementById('filter-service')?.value || '';
    const rating = document.getElementById('filter-rating')?.value || '';
    const status = document.getElementById('filter-status')?.value || '';
    const sentiment = document.getElementById('filter-sentiment')?.value || '';
    const search = document.getElementById('filter-search')?.value || '';
    const is_urgent = appState.adminFilters.is_urgent || '';

    const params = new URLSearchParams();
    if (service_id) params.append('service_id', service_id);
    if (rating) params.append('rating', rating);
    if (status) params.append('status', status);
    if (sentiment) params.append('sentiment', sentiment);
    if (search) params.append('search', search);
    if (is_urgent) params.append('is_urgent', is_urgent);

    const url = `/api/export/${format}?${params.toString()}`;
    window.open(url, '_blank');
    showToast(`Generating ${format.toUpperCase()} export file...`, 'info');
}
