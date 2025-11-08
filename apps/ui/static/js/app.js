// API Base URL
const API_BASE_URL = 'http://localhost:8000';

// State
let currentJobId = null;
let statusCheckInterval = null;

// Elements
const fileInput = document.getElementById('fileInput');
const dropZone = document.getElementById('dropZone');
const selectedFileDiv = document.getElementById('selectedFile');
const rulesTextArea = document.getElementById('rulesText');
const generateBtn = document.getElementById('generateBtn');
const statusSection = document.getElementById('statusSection');
const resultsSection = document.getElementById('resultsSection');
const errorSection = document.getElementById('errorSection');
const jobsHistory = document.getElementById('jobsHistory');

// Tab switching
document.querySelectorAll('.tab-btn').forEach(btn => {
    btn.addEventListener('click', () => {
        const tab = btn.dataset.tab;

        // Update active tab
        document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');

        // Show/hide content
        document.getElementById('file-tab').classList.toggle('hidden', tab !== 'file');
        document.getElementById('text-tab').classList.toggle('hidden', tab !== 'text');

        // Enable/disable generate button
        updateGenerateButton();
    });
});

// File upload - drag and drop
dropZone.addEventListener('click', () => fileInput.click());

dropZone.addEventListener('dragover', (e) => {
    e.preventDefault();
    dropZone.classList.add('dragover');
});

dropZone.addEventListener('dragleave', () => {
    dropZone.classList.remove('dragover');
});

dropZone.addEventListener('drop', (e) => {
    e.preventDefault();
    dropZone.classList.remove('dragover');

    const file = e.dataTransfer.files[0];
    if (file && (file.name.endsWith('.txt') || file.name.endsWith('.md'))) {
        handleFileSelect(file);
    } else {
        alert('Please upload a .txt or .md file');
    }
});

fileInput.addEventListener('change', (e) => {
    if (e.target.files.length > 0) {
        handleFileSelect(e.target.files[0]);
    }
});

function handleFileSelect(file) {
    selectedFileDiv.innerHTML = `
        <span>📄</span>
        <span><strong>${file.name}</strong> (${(file.size / 1024).toFixed(2)} KB)</span>
    `;
    selectedFileDiv.classList.remove('hidden');
    fileInput.files = createFileList(file);
    updateGenerateButton();
}

function createFileList(file) {
    const dt = new DataTransfer();
    dt.items.add(file);
    return dt.files;
}

// Text input
rulesTextArea.addEventListener('input', updateGenerateButton);

function updateGenerateButton() {
    const activeTab = document.querySelector('.tab-btn.active').dataset.tab;

    if (activeTab === 'file') {
        generateBtn.disabled = !fileInput.files.length;
    } else {
        generateBtn.disabled = !rulesTextArea.value.trim();
    }
}

// Generate code
generateBtn.addEventListener('click', async () => {
    const activeTab = document.querySelector('.tab-btn.active').dataset.tab;

    generateBtn.disabled = true;
    generateBtn.innerHTML = '⏳ Generating...';

    try {
        let response;

        if (activeTab === 'file') {
            const formData = new FormData();
            formData.append('file', fileInput.files[0]);

            response = await fetch(`${API_BASE_URL}/upload`, {
                method: 'POST',
                body: formData
            });
        } else {
            response = await fetch(`${API_BASE_URL}/generate`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ rules_text: rulesTextArea.value })
            });
        }

        if (!response.ok) throw new Error('Failed to start generation');

        const data = await response.json();
        currentJobId = data.job_id;

        showStatusSection(data);
        startStatusPolling();

    } catch (error) {
        showError(error.message);
    } finally {
        generateBtn.disabled = false;
        generateBtn.innerHTML = 'Generate C# Code';
    }
});

// Show status section
function showStatusSection(data) {
    statusSection.classList.remove('hidden');
    resultsSection.classList.add('hidden');
    errorSection.classList.add('hidden');

    document.getElementById('jobId').textContent = data.job_id;
    document.getElementById('jobStatus').textContent = data.status;
    document.getElementById('createdTime').textContent = new Date(data.created_at).toLocaleString();
    document.getElementById('progressFill').style.width = '25%';

    statusSection.scrollIntoView({ behavior: 'smooth' });
}

// Poll status
function startStatusPolling() {
    if (statusCheckInterval) clearInterval(statusCheckInterval);

    statusCheckInterval = setInterval(async () => {
        try {
            const response = await fetch(`${API_BASE_URL}/status/${currentJobId}`);
            const data = await response.json();

            updateStatus(data);

            if (data.status === 'completed') {
                clearInterval(statusCheckInterval);
                await fetchGeneratedCode();
            } else if (data.status === 'failed') {
                clearInterval(statusCheckInterval);
                showError(data.error || 'Code generation failed');
            }
        } catch (error) {
            console.error('Status check failed:', error);
        }
    }, 2000); // Check every 2 seconds
}

function updateStatus(data) {
    document.getElementById('jobStatus').textContent = data.status;

    const statusText = document.getElementById('statusText');
    const progressFill = document.getElementById('progressFill');

    switch (data.status) {
        case 'pending':
            statusText.textContent = 'Initializing...';
            progressFill.style.width = '25%';
            break;
        case 'processing':
            statusText.textContent = 'Generating code...';
            progressFill.style.width = '75%';
            break;
        case 'completed':
            statusText.textContent = 'Completed!';
            progressFill.style.width = '100%';
            break;
    }
}

// Fetch generated code
async function fetchGeneratedCode() {
    try {
        const response = await fetch(`${API_BASE_URL}/code/${currentJobId}`);
        const code = await response.text();

        showResults(code);
        loadJobsHistory();

    } catch (error) {
        showError('Failed to fetch generated code');
    }
}

function showResults(code) {
    statusSection.classList.add('hidden');
    resultsSection.classList.remove('hidden');

    // Parse code info
    const lines = code.split('\n').length;
    const classMatch = code.match(/class\s+(\w+)/);
    const className = classMatch ? classMatch[1] : 'Unknown';
    const methodMatches = code.match(/(?:public|private|protected)\s+\w+\s+\w+\s*\(/g);
    const methodCount = methodMatches ? methodMatches.length : 0;

    document.getElementById('className').textContent = className;
    document.getElementById('methodCount').textContent = methodCount;
    document.getElementById('lineCount').textContent = lines;
    document.getElementById('codePreview').textContent = code;

    resultsSection.scrollIntoView({ behavior: 'smooth' });
}

// Copy code
document.getElementById('copyBtn').addEventListener('click', () => {
    const code = document.getElementById('codePreview').textContent;
    navigator.clipboard.writeText(code).then(() => {
        const btn = document.getElementById('copyBtn');
        const originalText = btn.innerHTML;
        btn.innerHTML = '✅ Copied!';
        setTimeout(() => btn.innerHTML = originalText, 2000);
    });
});

// Download code
document.getElementById('downloadBtn').addEventListener('click', async () => {
    try {
        const response = await fetch(`${API_BASE_URL}/code/${currentJobId}`);
        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `${document.getElementById('className').textContent}.cs`;
        a.click();
        window.URL.revokeObjectURL(url);
    } catch (error) {
        alert('Failed to download file');
    }
});

// New generation
document.getElementById('newGenerationBtn').addEventListener('click', () => {
    resultsSection.classList.add('hidden');
    statusSection.classList.add('hidden');
    errorSection.classList.add('hidden');

    // Clear inputs
    fileInput.value = '';
    selectedFileDiv.classList.add('hidden');
    rulesTextArea.value = '';

    updateGenerateButton();
    window.scrollTo({ top: 0, behavior: 'smooth' });
});

// Retry on error
document.getElementById('retryBtn').addEventListener('click', () => {
    errorSection.classList.add('hidden');
    window.scrollTo({ top: 0, behavior: 'smooth' });
});

// Show error
function showError(message) {
    errorSection.classList.remove('hidden');
    statusSection.classList.add('hidden');
    resultsSection.classList.add('hidden');

    document.getElementById('errorMessage').textContent = message;
    errorSection.scrollIntoView({ behavior: 'smooth' });
}

// Load jobs history
async function loadJobsHistory() {
    try {
        const response = await fetch(`${API_BASE_URL}/jobs`);
        const data = await response.json();

        if (data.jobs && data.jobs.length > 0) {
            jobsHistory.innerHTML = data.jobs.slice(0, 10).map(job => `
                <div class="job-item" onclick="loadJob('${job.job_id}')">
                    <div class="job-info">
                        <strong>${job.job_id.substring(0, 8)}...</strong><br>
                        <small>${new Date(job.created_at).toLocaleString()}</small>
                    </div>
                    <span class="job-status ${job.status}">${job.status}</span>
                </div>
            `).join('');
        }
    } catch (error) {
        console.error('Failed to load jobs:', error);
    }
}

async function loadJob(jobId) {
    currentJobId = jobId;

    try {
        const response = await fetch(`${API_BASE_URL}/status/${jobId}`);
        const data = await response.json();

        if (data.status === 'completed' && data.code_available) {
            await fetchGeneratedCode();
        } else if (data.status === 'processing') {
            showStatusSection(data);
            startStatusPolling();
        } else if (data.status === 'failed') {
            showError(data.error || 'Generation failed');
        }
    } catch (error) {
        showError('Failed to load job');
    }
}

// Load jobs on page load
loadJobsHistory();
setInterval(loadJobsHistory, 10000); // Refresh every 10 seconds
