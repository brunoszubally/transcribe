// Audio Transcription Tool - Frontend JavaScript

let currentJobId = null;
let statusCheckInterval = null;
let selectedFile = null;

// Initialize app
document.addEventListener('DOMContentLoaded', () => {
    initializeUpload();
    checkHealth();
});

// Check backend health
async function checkHealth() {
    try {
        const response = await fetch('/api/health');
        const data = await response.json();

        if (!data.api_key_configured) {
            showError('ElevenLabs API kulcs nincs beállítva. Kérlek add meg a .env fájlban!');
        }
    } catch (error) {
        console.error('Health check failed:', error);
    }
}

// Initialize upload functionality
function initializeUpload() {
    const uploadArea = document.getElementById('upload-area');
    const fileInput = document.getElementById('file-input');
    const uploadBtn = document.getElementById('upload-btn');

    // Click to upload
    uploadArea.addEventListener('click', () => {
        if (uploadArea === event.target || uploadArea.contains(event.target)) {
            // Only trigger if not clicking the button
            if (!event.target.classList.contains('btn')) {
                fileInput.click();
            }
        }
    });

    // File input change
    fileInput.addEventListener('change', (e) => {
        handleFileSelect(e.target.files[0]);
    });

    // Drag and drop
    uploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadArea.classList.add('drag-over');
    });

    uploadArea.addEventListener('dragleave', () => {
        uploadArea.classList.remove('drag-over');
    });

    uploadArea.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadArea.classList.remove('drag-over');

        const files = e.dataTransfer.files;
        if (files.length > 0) {
            handleFileSelect(files[0]);
        }
    });

    // Upload button
    uploadBtn.addEventListener('click', uploadFile);

    // Download button
    document.getElementById('download-btn').addEventListener('click', downloadTranscriptions);
}

// Handle file selection
function handleFileSelect(file) {
    if (!file) return;

    // Validate file type
    const validTypes = ['application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', 'application/vnd.ms-excel'];
    if (!validTypes.includes(file.type) && !file.name.match(/\.(xlsx|xls)$/i)) {
        alert('Csak .xlsx vagy .xls fájlokat tölthetsz fel!');
        return;
    }

    selectedFile = file;
    document.getElementById('file-name').textContent = file.name;
    document.getElementById('upload-area').classList.add('hidden');
    document.getElementById('file-info').classList.remove('hidden');
}

// Reset upload
function resetUpload() {
    selectedFile = null;
    document.getElementById('file-input').value = '';
    document.getElementById('upload-area').classList.remove('hidden');
    document.getElementById('file-info').classList.add('hidden');
}

// Upload file
async function uploadFile() {
    if (!selectedFile) return;

    const formData = new FormData();
    formData.append('file', selectedFile);

    try {
        // Show progress section
        document.getElementById('upload-section').classList.add('hidden');
        document.getElementById('progress-section').classList.remove('hidden');

        const response = await fetch('/api/upload', {
            method: 'POST',
            body: formData
        });

        const data = await response.json();

        if (response.ok) {
            currentJobId = data.job_id;
            startStatusChecking();
        } else {
            showError(data.error || 'Hiba történt a feltöltés során');
        }
    } catch (error) {
        showError('Hálózati hiba történt: ' + error.message);
    }
}

// Start checking status
function startStatusChecking() {
    if (statusCheckInterval) {
        clearInterval(statusCheckInterval);
    }

    statusCheckInterval = setInterval(checkStatus, 1000);
    checkStatus(); // Check immediately
}

// Check processing status
async function checkStatus() {
    if (!currentJobId) return;

    try {
        const response = await fetch(`/api/status/${currentJobId}`);
        const data = await response.json();

        if (response.ok) {
            updateProgress(data);

            // Check if completed or error
            if (data.status === 'completed') {
                clearInterval(statusCheckInterval);
                showResults(data);
            } else if (data.status === 'error') {
                clearInterval(statusCheckInterval);
                showError(data.error || 'Ismeretlen hiba történt');
            }
        } else {
            clearInterval(statusCheckInterval);
            showError(data.error || 'Státusz lekérdezési hiba');
        }
    } catch (error) {
        clearInterval(statusCheckInterval);
        showError('Hálózati hiba a státusz lekérdezése során');
    }
}

// Update progress display
function updateProgress(data) {
    // Update progress bar
    const progressFill = document.getElementById('progress-fill');
    const progressText = document.getElementById('progress-text');
    progressFill.style.width = data.progress + '%';
    progressText.textContent = data.progress + '%';

    // Update status info
    document.getElementById('current-name').textContent = data.current_name || '-';

    // Translate step to Hungarian
    const stepTranslations = {
        'downloading': '⬇️ Letöltés',
        'transcribing': '🎙️ Transzkripció',
        'done': '✅ Kész'
    };
    document.getElementById('current-step').textContent = stepTranslations[data.current_step] || data.current_step || '-';

    document.getElementById('processed-count').textContent = `${data.current} / ${data.total}`;
    document.getElementById('success-count').textContent = data.completed;
    document.getElementById('failed-count').textContent = data.failed;

    // Show errors if any
    if (data.errors && data.errors.length > 0) {
        const errorsContainer = document.getElementById('errors-container');
        const errorsList = document.getElementById('errors-list');

        errorsContainer.classList.remove('hidden');
        errorsList.innerHTML = '';

        data.errors.forEach(err => {
            const li = document.createElement('li');
            li.textContent = `${err.name} - ${err.step}: ${err.error}`;
            errorsList.appendChild(li);
        });
    }
}

// Show results
function showResults(data) {
    document.getElementById('progress-section').classList.add('hidden');
    document.getElementById('results-section').classList.remove('hidden');

    // Update stats
    document.getElementById('total-processed').textContent = data.total;
    document.getElementById('total-success').textContent = data.completed;
    document.getElementById('total-failed').textContent = data.failed;
}

// Show error
function showError(message) {
    document.getElementById('upload-section').classList.add('hidden');
    document.getElementById('progress-section').classList.add('hidden');
    document.getElementById('results-section').classList.add('hidden');
    document.getElementById('error-section').classList.remove('hidden');
    document.getElementById('error-message').textContent = message;
}

// Download transcriptions
async function downloadTranscriptions() {
    if (!currentJobId) return;

    try {
        const response = await fetch(`/api/download/${currentJobId}`);

        if (response.ok) {
            const blob = await response.blob();
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `transcriptions_${currentJobId.substring(0, 8)}.zip`;
            document.body.appendChild(a);
            a.click();
            window.URL.revokeObjectURL(url);
            document.body.removeChild(a);
        } else {
            const data = await response.json();
            alert('Letöltési hiba: ' + (data.error || 'Ismeretlen hiba'));
        }
    } catch (error) {
        alert('Hálózati hiba a letöltés során: ' + error.message);
    }
}

// Reset all
function resetAll() {
    // Clear intervals
    if (statusCheckInterval) {
        clearInterval(statusCheckInterval);
    }

    // Reset state
    currentJobId = null;
    selectedFile = null;

    // Reset UI
    document.getElementById('upload-section').classList.remove('hidden');
    document.getElementById('progress-section').classList.add('hidden');
    document.getElementById('results-section').classList.add('hidden');
    document.getElementById('error-section').classList.add('hidden');

    resetUpload();

    // Reset progress
    document.getElementById('progress-fill').style.width = '0%';
    document.getElementById('progress-text').textContent = '0%';
    document.getElementById('errors-container').classList.add('hidden');
}
