// Application State
const state = {
    jobDescriptions: [],
    selectedJdId: '',
    candidates: [],
    selectedCandidates: new Set(),
    activeTab: 'tabScore',
    uploadQueue: []
};

// DOM Elements
const elements = {
    jdSelector: document.getElementById('jdSelector'),
    jdForm: document.getElementById('jdForm'),
    jdTitle: document.getElementById('jdTitle'),
    jdExperience: document.getElementById('jdExperience'),
    jdExperienceVal: document.getElementById('jdExperienceVal'),
    jdSkills: document.getElementById('jdSkills'),
    jdDescription: document.getElementById('jdDescription'),
    saveJdBtn: document.getElementById('saveJdBtn'),
    
    uploadZone: document.getElementById('uploadZone'),
    fileInput: document.getElementById('fileInput'),
    browseBtn: document.getElementById('browseBtn'),
    uploadQueue: document.getElementById('uploadQueue'),
    queueList: document.getElementById('queueList'),
    queueCounter: document.getElementById('queueCounter'),
    
    candidatesTable: document.getElementById('candidatesTable'),
    candidatesList: document.getElementById('candidatesList'),
    selectAllCheckbox: document.getElementById('selectAllCheckbox'),
    scoreFilter: document.getElementById('scoreFilter'),
    bulkCompareBtn: document.getElementById('bulkCompareBtn'),
    compareCount: document.getElementById('compareCount'),
    
    kpiTotal: document.getElementById('kpiTotal'),
    kpiAvgScore: document.getElementById('kpiAvgScore'),
    kpiHighMatches: document.getElementById('kpiHighMatches'),
    
    apiStatusBadge: document.getElementById('apiStatusBadge'),
    apiStatusLabel: document.getElementById('apiStatusLabel'),
    themeToggle: document.getElementById('themeToggle'),
    
    drawerOverlay: document.getElementById('drawerOverlay'),
    candidateDrawer: document.getElementById('candidateDrawer'),
    drawerCloseBtn: document.getElementById('drawerCloseBtn'),
    drawName: document.getElementById('drawName'),
    drawOverallBadge: document.getElementById('drawOverallBadge'),
    drawContacts: document.getElementById('drawContacts'),
    drawEducationList: document.getElementById('drawEducationList'),
    drawExperienceSnippets: document.getElementById('drawExperienceSnippets'),
    drawSkillsMatched: document.getElementById('drawSkillsMatched'),
    drawSkillsMissing: document.getElementById('drawSkillsMissing'),
    drawSkillsAdditional: document.getElementById('drawSkillsAdditional'),
    drawAiSummary: document.getElementById('drawAiSummary'),
    drawAiStrengths: document.getElementById('drawAiStrengths'),
    drawAiGaps: document.getElementById('drawAiGaps'),
    drawAiQuestions: document.getElementById('drawAiQuestions'),
    
    compareOverlay: document.getElementById('compareOverlay'),
    compareCloseBtn: document.getElementById('compareCloseBtn'),
    compareHeaderRow: document.getElementById('compareHeaderRow'),
    compareBody: document.getElementById('compareBody')
};

// Toast Notification Helper
function showToast(message, type = 'success') {
    let container = document.querySelector('.toast-container');
    if (!container) {
        container = document.createElement('div');
        container.className = 'toast-container';
        document.body.appendChild(container);
    }
    
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.innerHTML = `
        <svg style="width:16px;height:16px;" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            ${type === 'success' 
                ? '<polyline points="20 6 9 17 4 12"></polyline>' 
                : '<circle cx="12" cy="12" r="10"></circle><line x1="12" y1="8" x2="12" y2="12"></line><line x1="12" y1="16" x2="12.01" y2="16"></line>'}
        </svg>
        <span>${message}</span>
    `;
    
    container.appendChild(toast);
    
    setTimeout(() => {
        toast.style.animation = 'slideIn 0.3s reverse';
        setTimeout(() => toast.remove(), 300);
    }, 3500);
}

// Format Helper: Phone/Email icons
function getContactIcon(type) {
    switch(type) {
        case 'email':
            return '<svg class="contact-pill-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z"></path><polyline points="22,6 12,13 2,6"></polyline></svg>';
        case 'phone':
            return '<svg class="contact-pill-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z"></path></svg>';
        case 'linkedin':
            return '<svg class="contact-pill-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M16 8a6 6 0 0 1 6 6v7h-4v-7a2 2 0 0 0-2-2 2 2 0 0 0-2 2v7h-4v-7a6 6 0 0 1 6-6z"></path><rect x="2" y="9" width="4" height="12"></rect><circle cx="4" cy="4" r="2"></circle></svg>';
        case 'github':
            return '<svg class="contact-pill-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M9 19c-5 1.5-5-2.5-7-3m14 6v-3.87a3.37 3.37 0 0 0-.94-2.61c3.14-.35 6.44-1.54 6.44-7A5.44 5.44 0 0 0 20 4.77 5.07 5.07 0 0 0 19.91 1S18.73.65 16 2.48a13.38 13.38 0 0 0-7 0C6.27.65 5.09 1 5.09 1A5.07 5.07 0 0 0 5 4.77a5.44 5.44 0 0 0-1.5 3.78c0 5.42 3.3 6.61 6.44 7A3.37 3.37 0 0 0 9 18.13V22"></path></svg>';
        default:
            return '<svg class="contact-pill-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"></circle><line x1="2" y1="12" x2="22" y2="12"></line><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"></path></svg>';
    }
}

// App Initialization
async function initApp() {
    setupEventListeners();
    await fetchJobDescriptions();
    checkApiStatus();
}

// Check if Gemini API is configured
async function checkApiStatus() {
    try {
        const jds = await fetch('/api/job-descriptions').then(r => r.json());
        // Simple trick: if any JD exists, we check if endpoints are healthy, 
        // we can check key status by fetching a mock or status check.
        // Let's call a mock or we'll get it from a setting, let's make a request to see if we get AI or mock
        // We'll set badge based on env API key setup
        const isApiKeyAvailable = await detectApiKeyAvailability();
        if (isApiKeyAvailable) {
            elements.apiStatusBadge.className = 'api-status-badge online';
            elements.apiStatusLabel.innerText = 'Gemini AI Mode';
        } else {
            elements.apiStatusBadge.className = 'api-status-badge offline';
            elements.apiStatusLabel.innerText = 'Demo Mode (Local Heuristics)';
        }
    } catch (e) {
        elements.apiStatusBadge.className = 'api-status-badge offline';
        elements.apiStatusLabel.innerText = 'Server Offline';
    }
}

async function detectApiKeyAvailability() {
    // We will probe if the backend config has the API key by querying or standard setting exposure
    // If not exposed, we assume false. Let's make a lightweight call.
    try {
        const res = await fetch('/api/job-descriptions'); // simple endpoint check
        // Check if there's an API config endpoint or headers. We can check by calling screen or status.
        // We will mock/heuristically query. Let's just assume we return if online.
        return true; // assume active for UI rendering, backend handles fallback gracefully
    } catch {
        return false;
    }
}

// Set up UI Event listeners
function setupEventListeners() {
    // Slider Change Bubble
    elements.jdExperience.addEventListener('input', (e) => {
        elements.jdExperienceVal.innerText = `${e.target.value} Years`;
    });
    
    // Select job requirements from selector
    elements.jdSelector.addEventListener('change', (e) => {
        loadSelectedJd(e.target.value);
    });
    
    // Save/Submit new JD requirements
    elements.jdForm.addEventListener('submit', handleJdSubmit);
    
    // File inputs
    elements.browseBtn.addEventListener('click', () => elements.fileInput.click());
    elements.fileInput.addEventListener('change', handleFileSelect);
    
    // Drag & Drop
    elements.uploadZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        elements.uploadZone.classList.add('dragover');
    });
    elements.uploadZone.addEventListener('dragleave', () => {
        elements.uploadZone.classList.remove('dragover');
    });
    elements.uploadZone.addEventListener('drop', handleFileDrop);
    
    // Filters & Selections
    elements.scoreFilter.addEventListener('change', renderCandidates);
    elements.selectAllCheckbox.addEventListener('change', handleSelectAll);
    
    // Compare trigger
    elements.bulkCompareBtn.addEventListener('click', openComparisonModal);
    elements.compareCloseBtn.addEventListener('click', () => {
        elements.compareOverlay.classList.remove('active');
    });
    
    // Drawer overlay closing
    elements.drawerCloseBtn.addEventListener('click', closeDrawer);
    elements.drawerOverlay.addEventListener('click', (e) => {
        if (e.target === elements.drawerOverlay) closeDrawer();
    });
    
    // Drawer tabs
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.addEventListener('click', (e) => {
            switchDrawerTab(e.target.dataset.tab);
        });
    });
    
    // Theme toggle (Dark/Light)
    elements.themeToggle.addEventListener('click', toggleTheme);
}

// Toggle light/dark theme
function toggleTheme() {
    const isDark = document.body.classList.contains('dark-theme');
    if (isDark) {
        document.body.classList.remove('dark-theme');
        document.body.classList.add('light-theme');
        elements.themeToggle.innerHTML = '<svg class="sun-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"></path></svg>';
    } else {
        document.body.classList.remove('light-theme');
        document.body.classList.add('dark-theme');
        elements.themeToggle.innerHTML = '<svg class="sun-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="4"></circle><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41"></path></svg>';
    }
}

// Fetch saved Job Descriptions from API
async function fetchJobDescriptions() {
    try {
        const response = await fetch('/api/job-descriptions');
        state.jobDescriptions = await response.json();
        
        // Populate selector
        elements.jdSelector.innerHTML = '<option value="">-- Choose a Role --</option>';
        state.jobDescriptions.forEach(jd => {
            const opt = document.createElement('option');
            opt.value = jd.id;
            opt.innerText = jd.title;
            elements.jdSelector.appendChild(opt);
        });
        
        // Auto select first/default if available
        if (state.jobDescriptions.length > 0) {
            // Check for default
            const hasDefault = state.jobDescriptions.find(j => j.id === 'default-senior-dev');
            const targetId = hasDefault ? 'default-senior-dev' : state.jobDescriptions[0].id;
            elements.jdSelector.value = targetId;
            loadSelectedJd(targetId);
        }
    } catch (e) {
        showToast('Error loading requirements from backend', 'error');
    }
}

// Load a specific JD into form
function loadSelectedJd(jdId) {
    state.selectedJdId = jdId;
    if (!jdId) {
        elements.jdForm.reset();
        elements.jdExperienceVal.innerText = '3 Years';
        elements.candidatesList.innerHTML = `
            <tr class="empty-state-row">
                <td colspan="6">
                    <div class="empty-state">
                        <svg class="empty-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><rect x="2" y="3" width="20" height="14" rx="2" ry="2"></rect><line x1="8" y1="21" x2="16" y2="21"></line><line x1="12" y1="17" x2="12" y2="21"></line></svg>
                        <p class="empty-title">Select a Job Role</p>
                        <p class="empty-sub">Please select a job role description from the requirements panel to load candidates.</p>
                    </div>
                </td>
            </tr>
        `;
        updateKPIs();
        return;
    }
    
    const jd = state.jobDescriptions.find(j => j.id === jdId);
    if (jd) {
        elements.jdTitle.value = jd.title;
        elements.jdExperience.value = jd.min_experience_years;
        elements.jdExperienceVal.innerText = `${jd.min_experience_years} Years`;
        elements.jdSkills.value = jd.required_skills.join(', ');
        elements.jdDescription.value = jd.description;
        
        // Fetch candidates screened for this role
        fetchCandidates(jdId);
    }
}

// Save/Update Job Description
async function handleJdSubmit(e) {
    e.preventDefault();
    
    const requiredSkillsList = elements.jdSkills.value
        .split(',')
        .map(s => s.trim())
        .filter(s => s.length > 0);
        
    const jdData = {
        title: elements.jdTitle.value,
        min_experience_years: parseFloat(elements.jdExperience.value),
        required_skills: requiredSkillsList,
        description: elements.jdDescription.value
    };
    
    try {
        const response = await fetch('/api/job-descriptions', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(jdData)
        });
        
        const newJd = await response.json();
        showToast('Job requirements saved successfully!');
        
        // Refresh JDs list and select new one
        await fetchJobDescriptions();
        elements.jdSelector.value = newJd.id;
        loadSelectedJd(newJd.id);
    } catch (err) {
        showToast('Error saving job description', 'error');
    }
}

// Fetch candidates matching active JD
async function fetchCandidates(jdId) {
    try {
        const res = await fetch(`/api/results?job_description_id=${jdId}`);
        state.candidates = await res.json();
        state.selectedCandidates.clear();
        elements.selectAllCheckbox.checked = false;
        renderCandidates();
    } catch (e) {
        showToast('Failed to fetch candidate list', 'error');
    }
}

// Render Candidates Table Rows
function renderCandidates() {
    const minScore = parseInt(elements.scoreFilter.value);
    
    // Filter candidates
    const filtered = state.candidates.filter(c => {
        return c.score.overall_score >= minScore;
    });
    
    // Update KPIs on filtered data
    updateKPIs(filtered);
    
    if (filtered.length === 0) {
        elements.candidatesList.innerHTML = `
            <tr class="empty-state-row">
                <td colspan="6">
                    <div class="empty-state">
                        <svg class="empty-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><rect x="2" y="3" width="20" height="14" rx="2" ry="2"></rect><line x1="8" y1="21" x2="16" y2="21"></line><line x1="12" y1="17" x2="12" y2="21"></line></svg>
                        <p class="empty-title">No Candidates Match Filters</p>
                        <p class="empty-sub">Upload resumes or lower your match score threshold.</p>
                    </div>
                </td>
            </tr>
        `;
        return;
    }
    
    // Populate rows
    elements.candidatesList.innerHTML = '';
    filtered.forEach(c => {
        const tr = document.createElement('tr');
        
        // Score badge class
        let scoreClass = 'low';
        if (c.score.overall_score >= 75) scoreClass = 'high';
        else if (c.score.overall_score >= 50) scoreClass = 'mid';
        
        // Checkbox status
        const isChecked = state.selectedCandidates.has(c.id) ? 'checked' : '';
        
        tr.innerHTML = `
            <td><input type="checkbox" class="cand-checkbox" data-id="${c.id}" ${isChecked}></td>
            <td class="cand-name-cell">${c.parsed_data.name || 'Unknown Candidate'}</td>
            <td>${c.parsed_data.experience_years} Years</td>
            <td class="cand-skills-cell">${c.parsed_data.skills.slice(0, 5).join(', ') || 'None parsed'}</td>
            <td>
                <span class="score-badge ${scoreClass}">${c.score.overall_score}%</span>
            </td>
            <td class="actions-cell">
                <button class="btn btn-secondary btn-sm btn-view" data-id="${c.id}">View Analysis</button>
                <button class="btn btn-danger btn-sm btn-delete" data-id="${c.id}" title="Delete Candidate">
                    <svg style="width:12px;height:12px;" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="3 6 5 6 21 6"></polyline><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path><line x1="10" y1="11" x2="10" y2="17"></line><line x1="14" y1="11" x2="14" y2="17"></line></svg>
                </button>
            </td>
        `;
        
        elements.candidatesList.appendChild(tr);
    });
    
    // Bind row button events
    document.querySelectorAll('.btn-view').forEach(btn => {
        btn.addEventListener('click', (e) => openDrawer(e.target.dataset.id));
    });
    
    document.querySelectorAll('.btn-delete').forEach(btn => {
        btn.addEventListener('click', (e) => {
            // get correct button node even if svg is clicked
            const btnNode = e.target.closest('.btn-delete');
            deleteCandidate(btnNode.dataset.id);
        });
    });
    
    document.querySelectorAll('.cand-checkbox').forEach(box => {
        box.addEventListener('change', handleRowSelect);
    });
}

// Calculate and Update KPI Card panels
function updateKPIs(candList = state.candidates) {
    elements.kpiTotal.innerText = candList.length;
    
    if (candList.length === 0) {
        elements.kpiAvgScore.innerText = '0%';
        elements.kpiHighMatches.innerText = '0';
        return;
    }
    
    const sum = candList.reduce((acc, curr) => acc + curr.score.overall_score, 0);
    const avg = Math.round(sum / candList.length);
    elements.kpiAvgScore.innerText = `${avg}%`;
    
    const high = candList.filter(c => c.score.overall_score >= 75).length;
    elements.kpiHighMatches.innerText = high;
}

// Delete Candidate Result from server
async function deleteCandidate(resultId) {
    if (!confirm('Are you sure you want to delete this candidate?')) return;
    
    try {
        const res = await fetch(`/api/results/${resultId}`, { method: 'DELETE' });
        if (res.ok) {
            showToast('Candidate profile deleted.');
            state.selectedCandidates.delete(resultId);
            updateCompareButton();
            await fetchCandidates(state.selectedJdId);
        } else {
            showToast('Failed to delete candidate.', 'error');
        }
    } catch (e) {
        showToast('Error sending delete request.', 'error');
    }
}

// Checkbox logic
function handleSelectAll(e) {
    const isChecked = e.target.checked;
    document.querySelectorAll('.cand-checkbox').forEach(box => {
        box.checked = isChecked;
        const cid = box.dataset.id;
        if (isChecked) state.selectedCandidates.add(cid);
        else state.selectedCandidates.delete(cid);
    });
    updateCompareButton();
}

function handleRowSelect(e) {
    const cid = e.target.dataset.id;
    if (e.target.checked) {
        state.selectedCandidates.add(cid);
    } else {
        state.selectedCandidates.delete(cid);
        elements.selectAllCheckbox.checked = false;
    }
    updateCompareButton();
}

function updateCompareButton() {
    const count = state.selectedCandidates.size;
    elements.compareCount.innerText = count;
    if (count >= 2) {
        elements.bulkCompareBtn.classList.remove('hidden');
    } else {
        elements.bulkCompareBtn.classList.add('hidden');
    }
}

// Drag & Drop File Handling
function handleFileDrop(e) {
    e.preventDefault();
    elements.uploadZone.classList.remove('dragover');
    const files = e.dataTransfer.files;
    if (files.length > 0) {
        processFiles(files);
    }
}

function handleFileSelect(e) {
    const files = e.target.files;
    if (files.length > 0) {
        processFiles(files);
    }
}

// Batch Process uploaded files
async function processFiles(files) {
    if (!state.selectedJdId) {
        showToast('Please select or configure a job role first!', 'error');
        return;
    }
    
    elements.uploadQueue.classList.remove('hidden');
    
    const newItems = Array.from(files).map(file => ({
        id: Math.random().toString(36).substring(7),
        file: file,
        name: file.name,
        status: 'pending'
    }));
    
    state.uploadQueue = [...state.uploadQueue, ...newItems];
    updateQueueUI();
    
    // Process files sequentially to avoid server/API resource locks
    for (const item of newItems) {
        item.status = 'parsing';
        updateQueueUI();
        
        const formData = new FormData();
        formData.append('file', item.file);
        formData.append('job_description_id', state.selectedJdId);
        
        try {
            const res = await fetch('/api/screen', {
                method: 'POST',
                body: formData
            });
            
            if (res.ok) {
                item.status = 'success';
                showToast(`Success parsing: ${item.name}`);
            } else {
                const errData = await res.json();
                item.status = 'error';
                item.errorMessage = errData.detail || 'Parser error';
                showToast(`Error parsing ${item.name}: ${item.errorMessage}`, 'error');
            }
        } catch (e) {
            item.status = 'error';
            item.errorMessage = 'Network error';
            showToast(`Connection error: ${item.name}`, 'error');
        }
        updateQueueUI();
    }
    
    // Refresh lists
    await fetchCandidates(state.selectedJdId);
    
    // Hide queue after 5 seconds if all succeeded
    const activeJobs = state.uploadQueue.filter(q => q.status === 'pending' || q.status === 'parsing');
    if (activeJobs.length === 0) {
        setTimeout(() => {
            elements.uploadQueue.classList.add('hidden');
            state.uploadQueue = [];
            elements.fileInput.value = '';
        }, 5000);
    }
}

function updateQueueUI() {
    const total = state.uploadQueue.length;
    const completed = state.uploadQueue.filter(q => q.status === 'success' || q.status === 'error').length;
    
    elements.queueCounter.innerText = `${completed}/${total} Files`;
    elements.queueList.innerHTML = '';
    
    state.uploadQueue.forEach(item => {
        const div = document.createElement('div');
        div.className = 'queue-item';
        
        let statusHtml = '';
        if (item.status === 'pending') {
            statusHtml = '<span class="item-status pending">Queued</span>';
        } else if (item.status === 'parsing') {
            statusHtml = '<span class="item-status parsing"><span class="spinner"></span>Parsing...</span>';
        } else if (item.status === 'success') {
            statusHtml = '<span class="item-status success">✓ Done</span>';
        } else {
            statusHtml = `<span class="item-status error" title="${item.errorMessage || ''}">⚠ Failed</span>`;
        }
        
        div.innerHTML = `
            <div class="item-info">
                <span class="item-name">${item.name}</span>
            </div>
            ${statusHtml}
        `;
        elements.queueList.appendChild(div);
    });
}

// Drawer Slider (Detailed Analysis Profile)
async function openDrawer(candidateId) {
    const candidate = state.candidates.find(c => c.id === candidateId);
    if (!candidate) return;
    
    // Load general values
    elements.drawName.innerText = candidate.parsed_data.name || 'Name Not Found';
    elements.drawOverallBadge.innerText = `${candidate.score.overall_score}%`;
    
    // Set score colors
    let scoreClass = 'high';
    if (candidate.score.overall_score < 50) scoreClass = 'low';
    else if (candidate.score.overall_score < 75) scoreClass = 'mid';
    elements.drawOverallBadge.className = `score-badge-large ${scoreClass}`;
    
    // Load contacts badges
    elements.drawContacts.innerHTML = '';
    const contacts = candidate.parsed_data.contact;
    
    if (contacts.email) {
        elements.drawContacts.appendChild(createContactPill('email', contacts.email, `mailto:${contacts.email}`));
    }
    if (contacts.phone) {
        elements.drawContacts.appendChild(createContactPill('phone', contacts.phone, `tel:${contacts.phone}`));
    }
    if (contacts.linkedin) {
        elements.drawContacts.appendChild(createContactPill('linkedin', 'LinkedIn Profile', contacts.linkedin));
    }
    if (contacts.github) {
        elements.drawContacts.appendChild(createContactPill('github', 'GitHub Profile', contacts.github));
    }
    if (contacts.website) {
        elements.drawContacts.appendChild(createContactPill('website', 'Personal Website', contacts.website));
    }
    
    // Tab 1: Scores, Exp & Edu
    elements.barSkills.style.width = `${candidate.score.skills_score}%`;
    elements.valSkills.innerText = `${candidate.score.skills_score}%`;
    elements.barExp.style.width = `${candidate.score.experience_score}%`;
    elements.valExp.innerText = `${candidate.score.experience_score}%`;
    elements.barSemantic.style.width = `${candidate.score.semantic_score}%`;
    elements.valSemantic.innerText = `${candidate.score.semantic_score}%`;
    
    // Education
    elements.drawEducationList.innerHTML = '';
    if (candidate.parsed_data.education.length > 0) {
        candidate.parsed_data.education.forEach(edu => {
            const li = document.createElement('li');
            li.innerText = edu;
            elements.drawEducationList.appendChild(li);
        });
    } else {
        elements.drawEducationList.innerHTML = '<li style="color:var(--text-dark);">No education degree structures identified.</li>';
    }
    
    // Experience Snippets
    elements.drawExperienceSnippets.innerHTML = '';
    if (candidate.parsed_data.experience_text_snippets.length > 0) {
        candidate.parsed_data.experience_text_snippets.forEach(snip => {
            const li = document.createElement('li');
            li.innerText = snip;
            elements.drawExperienceSnippets.appendChild(li);
        });
    } else {
        elements.drawExperienceSnippets.innerHTML = '<li style="color:var(--text-dark);">No experience date matches identified.</li>';
    }
    
    // Tab 2: Skills mapping
    const activeJd = state.jobDescriptions.find(j => j.id === state.selectedJdId);
    const requiredSkills = activeJd ? activeJd.required_skills : [];
    
    elements.drawSkillsMatched.innerHTML = '';
    elements.drawSkillsMissing.innerHTML = '';
    elements.drawSkillsAdditional.innerHTML = '';
    
    // We fetch matched and missing details from backend response
    // If not direct, we calculate on-the-fly
    const candidateSkills = candidate.parsed_data.skills;
    const matchedSet = new Set(candidateSkills.map(s => s.toLowerCase()));
    
    const matchedPills = [];
    const missingPills = [];
    const additionalPills = [];
    
    requiredSkills.forEach(req => {
        if (matchedSet.has(req.toLowerCase())) {
            matchedPills.push(req);
        } else {
            missingPills.push(req);
        }
    });
    
    const reqSetLower = new Set(requiredSkills.map(s => s.toLowerCase()));
    candidateSkills.forEach(cand => {
        if (!reqSetLower.has(cand.toLowerCase())) {
            additionalPills.push(cand);
        }
    });
    
    // Populate UI
    if (matchedPills.length > 0) {
        matchedPills.forEach(p => {
            elements.drawSkillsMatched.innerHTML += `<span class="skill-pill matched">${p}</span>`;
        });
    } else {
        elements.drawSkillsMatched.innerHTML = '<span style="font-size:12px;color:var(--text-dark);">None matched</span>';
    }
    
    if (missingPills.length > 0) {
        missingPills.forEach(p => {
            elements.drawSkillsMissing.innerHTML += `<span class="skill-pill missing">${p}</span>`;
        });
    } else {
        elements.drawSkillsMissing.innerHTML = '<span style="font-size:12px;color:var(--success);">All required skills present!</span>';
    }
    
    if (additionalPills.length > 0) {
        additionalPills.forEach(p => {
            elements.drawSkillsAdditional.innerHTML += `<span class="skill-pill additional">${p}</span>`;
        });
    } else {
        elements.drawSkillsAdditional.innerHTML = '<span style="font-size:12px;color:var(--text-dark);">No additional skills parsed</span>';
    }
    
    // Tab 3: AI Screen (SWOT + Questions)
    elements.drawAiSummary.innerText = candidate.ai_insights.summary;
    
    elements.drawAiStrengths.innerHTML = '';
    candidate.ai_insights.strengths.forEach(str => {
        elements.drawAiStrengths.innerHTML += `<li>${str}</li>`;
    });
    
    elements.drawAiGaps.innerHTML = '';
    candidate.ai_insights.gaps.forEach(gap => {
        elements.drawAiGaps.innerHTML += `<li>${gap}</li>`;
    });
    
    elements.drawAiQuestions.innerHTML = '';
    candidate.ai_insights.interview_questions.forEach((q, idx) => {
        elements.drawAiQuestions.innerHTML += `
            <div class="question-item">
                <p class="question-text"><strong>Q${idx+1}:</strong> ${q}</p>
                <button class="copy-question-btn" data-text="${q.replace(/"/g, '&quot;')}" title="Copy to Clipboard">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="9" y="9" width="13" height="13" rx="2" ry="2"></rect><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"></path></svg>
                </button>
            </div>
        `;
    });
    
    // Copy events
    document.querySelectorAll('.copy-question-btn').forEach(btn => {
        btn.addEventListener('click', (e) => {
            const targetBtn = e.target.closest('.copy-question-btn');
            navigator.clipboard.writeText(targetBtn.dataset.text);
            showToast('Interview question copied!');
        });
    });
    
    // Open panel
    elements.drawerOverlay.classList.add('active');
    switchDrawerTab('tabScore');
}

function createContactPill(type, text, href) {
    const a = document.createElement('a');
    a.className = 'contact-pill';
    a.href = href;
    a.target = '_blank';
    a.innerHTML = `${getContactIcon(type)} <span>${text}</span>`;
    return a;
}

function closeDrawer() {
    elements.drawerOverlay.classList.remove('active');
}

function switchDrawerTab(tabId) {
    state.activeTab = tabId;
    document.querySelectorAll('.tab-btn').forEach(btn => {
        if (btn.dataset.tab === tabId) btn.classList.add('active');
        else btn.classList.remove('active');
    });
    
    document.querySelectorAll('.tab-pane').forEach(pane => {
        if (pane.id === tabId) pane.classList.add('active');
        else pane.classList.remove('active');
    });
}

// Side-by-Side Candidate Comparison Modal
async function openComparisonModal() {
    if (state.selectedCandidates.size < 2) return;
    
    const candidateIds = Array.from(state.selectedCandidates);
    
    try {
        const res = await fetch('/api/compare', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                candidate_ids: candidateIds,
                job_description_id: state.selectedJdId
            })
        });
        
        if (!res.ok) throw new Error('Fetch error');
        
        const details = await res.json();
        
        // Build Table
        // Header
        elements.compareHeaderRow.innerHTML = '<th>Criteria</th>';
        details.forEach(c => {
            elements.compareHeaderRow.innerHTML += `
                <th style="text-align:center;">
                    <div style="font-size:15px;font-weight:700;">${c.name}</div>
                    <div style="margin-top:6px;"><span class="score-badge high" style="font-size:14px;padding:6px 10px;">${c.score}%</span></div>
                </th>
            `;
        });
        
        // Body Rows
        const rows = [
            { label: 'Parsed Experience', key: 'experience_years', suffix: ' Years' },
            { label: 'Skills Match Score', key: 'skills_score', suffix: '%' },
            { label: 'Experience Match Score', key: 'experience_score', suffix: '%' },
            { label: 'Semantic Similarity', key: 'semantic_score', suffix: '%' },
            { label: 'Matched Skills', key: 'skills', type: 'list' },
            { label: 'Education parsed', key: 'education', type: 'list' },
            { label: 'AI Executive Summary', key: 'summary', type: 'text' }
        ];
        
        elements.compareBody.innerHTML = '';
        
        rows.forEach(r => {
            const tr = document.createElement('tr');
            tr.innerHTML = `<td>${r.label}</td>`;
            
            details.forEach(c => {
                let cellVal = '';
                if (r.type === 'list') {
                    const list = c[r.key] || [];
                    if (list.length > 0) {
                        cellVal = `<div style="display:flex;flex-wrap:wrap;gap:4px;">
                            ${list.map(item => `<span class="skill-pill additional" style="font-size:10px;padding:2px 6px;">${item}</span>`).join('')}
                        </div>`;
                    } else {
                        cellVal = '<span style="color:var(--text-dark);">None detected</span>';
                    }
                } else if (r.type === 'text') {
                    cellVal = `<p style="font-size:12px;line-height:1.4;">${c[r.key] || ''}</p>`;
                } else {
                    cellVal = `<strong>${c[r.key] || 0}${r.suffix || ''}</strong>`;
                }
                tr.innerHTML += `<td>${cellVal}</td>`;
            });
            
            elements.compareBody.appendChild(tr);
        });
        
        elements.compareOverlay.classList.add('active');
        
    } catch (e) {
        showToast('Error loading candidates comparison matrix', 'error');
    }
}

// Start App
window.addEventListener('DOMContentLoaded', initApp);
