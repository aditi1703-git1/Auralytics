// Auralytics Web UI - Analysis Page JavaScript

let currentJobId = null;
let statusCheckInterval = null;

$(document).ready(function() {
    // Form submission
    $('#analysisForm').on('submit', async function(e) {
        e.preventDefault();
        
        const evidenceFile = $('#evidenceFile')[0].files[0];
        const referenceFile = $('#referenceFile')[0].files[0];
        const caseId = $('#caseId').val().trim();
        
        // Validate evidence file
        if (!evidenceFile) {
            showToast('Please select an evidence audio file', 'danger');
            return;
        }
        
        // Check file size
        const maxSize = 100 * 1024 * 1024; // 100MB
        if (evidenceFile.size > maxSize) {
            showToast(`Evidence file is too large. Maximum size is ${formatBytes(maxSize)}`, 'danger');
            return;
        }
        
        if (referenceFile && referenceFile.size > maxSize) {
            showToast(`Reference file is too large. Maximum size is ${formatBytes(maxSize)}`, 'danger');
            return;
        }
        
        // Disable form
        $('#submitBtn').prop('disabled', true).html('<i class="bi bi-hourglass-split"></i> Uploading...');
        
        try {
            // Upload files
            showToast('Uploading audio files...', 'info');
            const uploadResult = await uploadFiles(evidenceFile, referenceFile);
            
            // Get analysis options
            const options = {
                skip_speaker_verification: !$('#enableSpeaker').is(':checked'),
                skip_transcription: !$('#enableTranscription').is(':checked'),
                skip_tampering: !$('#enableTampering').is(':checked'),
                noisy: $('#noisyAudio').is(':checked'),
                quick_mode: $('#quickMode').is(':checked')
            };
            
            // Start analysis
            showToast('Starting analysis...', 'info');
            const analysisResult = await startAnalysis(
                uploadResult.evidence_path,
                uploadResult.reference_path,
                caseId,
                options
            );
            
            currentJobId = analysisResult.job_id;
            
            // Show progress section
            $('#analysisForm').hide();
            $('#progressSection').show();
            $('#progressCaseId').text(analysisResult.case_id);
            $('#progressJobId').text(analysisResult.job_id);
            
            showToast('Analysis started successfully!', 'success');
            
            // Start polling for status
            startStatusPolling();
            
        } catch (error) {
            showToast(`Error: ${error.message}`, 'danger');
            $('#submitBtn').prop('disabled', false).html('<i class="bi bi-play-circle"></i> Start Analysis');
        }
    });
    
    // File input change handlers
    $('#evidenceFile').on('change', function() {
        const file = this.files[0];
        if (file) {
            const fileInfo = `${file.name} (${formatBytes(file.size)})`;
            $(this).next('.form-text').text(fileInfo);
        }
    });
    
    $('#referenceFile').on('change', function() {
        const file = this.files[0];
        if (file) {
            const fileInfo = `${file.name} (${formatBytes(file.size)})`;
            $(this).next('.form-text').text(fileInfo);
        }
    });
    
    // Speaker verification checkbox handler
    $('#enableSpeaker').on('change', function() {
        if (!this.checked) {
            $('#referenceFile').prop('required', false);
        } else {
            $('#referenceFile').prop('required', true);
        }
    });
});

function startStatusPolling() {
    // Poll every 2 seconds
    statusCheckInterval = setInterval(async () => {
        try {
            const status = await getJobStatus(currentJobId);
            updateProgress(status);
            
            if (status.status === 'completed') {
                clearInterval(statusCheckInterval);
                showToast('Analysis completed!', 'success');
                
                // Redirect to results page after 2 seconds
                setTimeout(() => {
                    window.location.href = `/results?job_id=${currentJobId}`;
                }, 2000);
            } else if (status.status === 'failed') {
                clearInterval(statusCheckInterval);
                showToast(`Analysis failed: ${status.error}`, 'danger');
                
                // Re-enable form
                $('#progressSection').hide();
                $('#analysisForm').show();
                $('#submitBtn').prop('disabled', false).html('<i class="bi bi-play-circle"></i> Start Analysis');
            }
        } catch (error) {
            console.error('Status check error:', error);
        }
    }, 2000);
}

function updateProgress(status) {
    const progress = status.progress || 0;

    // Update progress bar
    $('#progressBar')
        .css('width', `${progress}%`)
        .text(`${progress}%`);

    // Update status text
    let statusText = 'Processing...';

    if (progress < 20) {
        statusText = 'Initializing...';
    } else if (progress < 30) {
        statusText = 'Ingesting audio...';
    } else if (progress < 50) {
        statusText = 'Running speaker verification...';
    } else if (progress < 70) {
        statusText = 'Transcribing audio...';
    } else if (progress < 85) {
        statusText = 'Detecting tampering...';
    } else if (progress < 90) {
        statusText = 'Analyzing results...';
    } else if (progress < 100) {
        statusText = 'Generating report...';
    } else {
        statusText = 'Completed!';
    }

    $('#progressStatus').text(statusText);
}

// Cleanup on page unload
$(window).on('beforeunload', function() {
    if (statusCheckInterval) {
        clearInterval(statusCheckInterval);
    }
});

