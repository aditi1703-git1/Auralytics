// Auralytics Web UI - Results Page JavaScript

let currentCaseId = null;

$(document).ready(function() {
    // Get job ID from URL
    const urlParams = new URLSearchParams(window.location.search);
    const jobId = urlParams.get('job_id');
    
    if (!jobId) {
        showError('No job ID provided');
        return;
    }
    
    // Load results
    loadResults(jobId);
});

async function loadResults(jobId) {
    try {
        // Get job status
        const job = await getJobStatus(jobId);
        
        if (job.status !== 'completed') {
            showError('Analysis not completed yet');
            return;
        }
        
        // Get results
        const results = await getResults(jobId);
        
        // Store case ID
        currentCaseId = job.case_id;
        
        // Display results
        displayResults(job, results);
        
    } catch (error) {
        showError(error.message);
    }
}

function displayResults(job, results) {
    // Hide loading, show results
    $('#loadingSection').hide();
    $('#resultsSection').show();
    
    // Case information
    $('#caseId').text(job.case_id);
    $('#jobId').text(job.id);
    $('#status').html('<span class="badge bg-success">Completed</span>');
    $('#completedAt').text(formatDate(job.completed_at));
    
    // Speaker verification results
    if (results.speaker_verification) {
        displaySpeakerResults(results.speaker_verification);
    }
    
    // Transcription results
    if (results.transcription) {
        displayTranscriptionResults(results.transcription);
    }
    
    // Tampering detection results
    if (results.tampering_detection) {
        displayTamperingResults(results.tampering_detection);
    }
    
    // Setup download buttons
    setupDownloadButtons(job.case_id);
}

function displaySpeakerResults(data) {
    $('#speakerResults').show();
    
    const verdict = data.verdict || 'UNKNOWN';
    const similarity = (data.similarity_score || 0) * 100;
    const confidence = (data.confidence || 0) * 100;
    
    $('#speakerVerdict').html(getVerdictBadge(verdict));
    $('#similarityScore').text(`${similarity.toFixed(1)}%`);
    $('#similarityBar')
        .css('width', `${similarity}%`)
        .removeClass('bg-success bg-warning bg-danger')
        .addClass(similarity >= 80 ? 'bg-success' : similarity >= 50 ? 'bg-warning' : 'bg-danger');
    
    $('#speakerConfidence').html(`
        <div class="progress" style="height: 25px;">
            <div class="progress-bar ${confidence >= 70 ? 'bg-success' : confidence >= 40 ? 'bg-warning' : 'bg-danger'}" 
                 role="progressbar" style="width: ${confidence}%">
                ${confidence.toFixed(1)}%
            </div>
        </div>
    `);
}

function displayTranscriptionResults(data) {
    $('#transcriptionResults').show();

    // ✅ Support both 'text' (backend) and 'transcript' (legacy) keys
    const transcript = data.text || data.transcript || '[No transcript available]';
    const wordCount = data.word_count || 0;
    const confidence = ((data.confidence || 0) * 100).toFixed(1);

    $('#transcript').text(transcript);
    $('#wordCount').text(wordCount);
    $('#transcriptConfidence').html(`
        <div class="progress" style="height: 25px;">
            <div class="progress-bar ${confidence >= 70 ? 'bg-success' : confidence >= 40 ? 'bg-warning' : 'bg-danger'}"
                 role="progressbar" style="width: ${confidence}%">
                ${confidence}%
            </div>
        </div>
    `);
}

function displayTamperingResults(data) {
    $('#tamperingResults').show();

    const verdict = data.verdict || 'UNKNOWN';
    const confidence = ((data.mean_confidence || 0) * 100).toFixed(1);
    const tamperedPct = ((data.tampered_percentage || 0) * 100).toFixed(1);
    const tamperedCount = data.tampered_count || 0;
    const totalSegments = data.total_segments || 0;

    $('#tamperingVerdict').html(getVerdictBadge(verdict));
    $('#tamperingConfidence').html(`
        <div class="progress" style="height: 25px;">
            <div class="progress-bar ${confidence >= 70 ? 'bg-success' : confidence >= 40 ? 'bg-warning' : 'bg-danger'}"
                 role="progressbar" style="width: ${confidence}%">
                ${confidence}%
            </div>
        </div>
    `);
    $('#tamperedPercentage').html(`
        <div class="progress" style="height: 25px;">
            <div class="progress-bar bg-danger" role="progressbar" style="width: ${tamperedPct}%">
                ${tamperedPct}%
            </div>
        </div>
    `);

    // Display segment counts
    $('#tamperedSegments').html(`<span class="badge bg-danger fs-6">${tamperedCount}</span>`);
    $('#totalSegments').html(`<span class="badge bg-secondary fs-6">${totalSegments}</span>`);

    // Load timeline graph
    const graphUrl = `/api/graph/${currentCaseId}?t=${Date.now()}`;
    $('#timelineGraph')
        .attr('src', graphUrl)
        .on('load', function() {
            $('#graphError').hide();
            $(this).show();
        })
        .on('error', function() {
            console.error('Failed to load timeline graph');
            $(this).hide();
            $('#graphError').show();
        });

    // Setup download graph button
    $('#downloadGraph').on('click', function() {
        window.location.href = graphUrl;
    });
}

function setupDownloadButtons(caseId) {
    $('#downloadJson').on('click', function() {
        downloadReport(caseId, 'json');
    });
    
    $('#downloadTxt').on('click', function() {
        downloadReport(caseId, 'txt');
    });
    
    $('#downloadPdf').on('click', function() {
        downloadReport(caseId, 'pdf');
    });
}

function showError(message) {
    $('#loadingSection').hide();
    $('#resultsSection').hide();
    $('#errorSection').show();
    $('#errorMessage').text(message);
}

