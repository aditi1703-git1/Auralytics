// Auralytics Web UI - Main JavaScript

// Utility Functions
function showToast(message, type = 'info') {
    // Simple toast notification
    const toast = $('<div>')
        .addClass(`alert alert-${type} alert-dismissible fade show position-fixed`)
        .css({
            'top': '20px',
            'right': '20px',
            'z-index': '9999',
            'min-width': '300px'
        })
        .html(`
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        `);
    
    $('body').append(toast);
    
    setTimeout(() => {
        toast.alert('close');
    }, 5000);
}

function formatBytes(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
}

function formatDate(isoString) {
    if (!isoString) return 'N/A';
    const date = new Date(isoString);
    return date.toLocaleString();
}

function getVerdictClass(verdict) {
    const verdictLower = verdict.toLowerCase();
    
    if (verdictLower.includes('match') && !verdictLower.includes('no')) {
        return 'verdict-match';
    } else if (verdictLower.includes('no_match') || verdictLower.includes('no match')) {
        return 'verdict-no-match';
    } else if (verdictLower.includes('uncertain')) {
        return 'verdict-uncertain';
    } else if (verdictLower.includes('authentic')) {
        return 'verdict-authentic';
    } else if (verdictLower.includes('tampered')) {
        return 'verdict-tampered';
    }
    
    return '';
}

function getVerdictBadge(verdict) {
    const verdictLower = verdict.toLowerCase();
    
    if (verdictLower.includes('match') && !verdictLower.includes('no')) {
        return `<span class="badge bg-success">${verdict}</span>`;
    } else if (verdictLower.includes('no_match') || verdictLower.includes('no match')) {
        return `<span class="badge bg-danger">${verdict}</span>`;
    } else if (verdictLower.includes('uncertain')) {
        return `<span class="badge bg-warning">${verdict}</span>`;
    } else if (verdictLower.includes('authentic')) {
        return `<span class="badge bg-success">${verdict}</span>`;
    } else if (verdictLower.includes('tampered')) {
        return `<span class="badge bg-danger">${verdict}</span>`;
    }
    
    return `<span class="badge bg-secondary">${verdict}</span>`;
}

// API Functions
async function checkSystemStatus() {
    try {
        const response = await fetch('/api/status');
        const data = await response.json();
        return data;
    } catch (error) {
        console.error('Failed to check system status:', error);
        return null;
    }
}

async function uploadFiles(evidenceFile, referenceFile = null) {
    const formData = new FormData();
    formData.append('evidence', evidenceFile);
    
    if (referenceFile) {
        formData.append('reference', referenceFile);
    }
    
    try {
        const response = await fetch('/api/upload', {
            method: 'POST',
            body: formData
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.error || 'Upload failed');
        }
        
        return await response.json();
    } catch (error) {
        console.error('Upload error:', error);
        throw error;
    }
}

async function startAnalysis(evidencePath, referencePath, caseId, options) {
    try {
        const response = await fetch('/api/analyze', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                evidence_path: evidencePath,
                reference_path: referencePath,
                case_id: caseId,
                ...options
            })
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.error || 'Analysis failed to start');
        }
        
        return await response.json();
    } catch (error) {
        console.error('Analysis start error:', error);
        throw error;
    }
}

async function getJobStatus(jobId) {
    try {
        const response = await fetch(`/api/job/${jobId}`);
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.error || 'Failed to get job status');
        }
        
        return await response.json();
    } catch (error) {
        console.error('Job status error:', error);
        throw error;
    }
}

async function getResults(jobId) {
    try {
        const response = await fetch(`/api/results/${jobId}`);
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.error || 'Failed to get results');
        }
        
        return await response.json();
    } catch (error) {
        console.error('Results error:', error);
        throw error;
    }
}

function downloadReport(caseId, format) {
    window.location.href = `/api/report/${caseId}/${format}`;
}

// Initialize on page load
$(document).ready(function() {
    // Add fade-in animation to cards
    $('.card').addClass('fade-in');
    
    // Initialize tooltips
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
    
    // Check system status on home page
    if (window.location.pathname === '/') {
        checkSystemStatus().then(status => {
            if (status) {
                console.log('System status:', status);
            }
        });
    }
});

