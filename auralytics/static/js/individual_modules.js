// Individual Module Execution
let currentCaseId = null;
let audioPath = null;
let referencePath = null;

// Mode switching
$(document).ready(function() {
    console.log('Individual modules script loaded');

    // Toggle between all modules and individual modes
    $('input[name="analysisMode"]').on('change', function() {
        console.log('Mode changed to:', $(this).val());
        if ($(this).val() === 'all') {
            $('#allModesSection').show();
            $('#individualModesSection').hide();
        } else {
            $('#allModesSection').hide();
            $('#individualModesSection').show();
        }
    });
});

// Initialize session for individual modules
function initializeIndividualSession() {
    const evidenceFile = $('#evidenceAudio')[0].files[0];
    const referenceFile = $('#referenceAudio')[0].files[0];
    const caseIdInput = $('#caseId').val();

    console.log('Initializing session...');
    console.log('Evidence file:', evidenceFile);
    console.log('Reference file:', referenceFile);
    console.log('Case ID input:', caseIdInput);

    if (!evidenceFile) {
        alert('Please upload evidence audio first!');
        return false;
    }

    // Generate case ID if not provided
    if (!currentCaseId) {
        currentCaseId = caseIdInput || 'CASE_' + Date.now();
        console.log('Generated case ID:', currentCaseId);
    }

    // Upload files if not already uploaded
    if (!audioPath) {
        console.log('Uploading files...');
        const formData = new FormData();
        formData.append('evidence', evidenceFile);
        if (referenceFile) {
            formData.append('reference', referenceFile);
        }

        let uploadSuccess = false;
        $.ajax({
            url: '/api/upload',
            type: 'POST',
            data: formData,
            processData: false,
            contentType: false,
            success: function(response) {
                console.log('Upload response:', response);
                audioPath = response.evidence_path;
                referencePath = response.reference_path;
                uploadSuccess = true;
            },
            error: function(xhr) {
                console.error('Upload failed:', xhr);
                alert('Failed to upload files: ' + (xhr.responseJSON?.error || 'Unknown error'));
                uploadSuccess = false;
            },
            async: false  // Wait for upload to complete
        });

        if (!uploadSuccess) {
            return false;
        }
    }

    console.log('Session initialized:', {
        caseId: currentCaseId,
        audioPath: audioPath,
        referencePath: referencePath
    });

    return true;
}

// R1: Speaker Verification
$('#runR1Btn').on('click', function() {
    console.log('R1 button clicked');

    if (!initializeIndividualSession()) {
        console.error('Session initialization failed');
        return;
    }

    if (!referencePath) {
        alert('Reference audio is required for speaker verification!');
        return;
    }

    const btn = $(this);
    btn.prop('disabled', true);
    $('#r1Status').show();
    $('#r1Progress').css('width', '10%').text('10%');
    $('#r1StatusText').text('Initializing...');

    const requestData = {
        module: 'r1',
        case_id: currentCaseId,
        audio_path: audioPath,
        reference_path: referencePath
    };

    console.log('Sending R1 request:', requestData);

    $.ajax({
        url: '/api/run-module',
        type: 'POST',
        contentType: 'application/json',
        data: JSON.stringify(requestData),
        success: function(response) {
            console.log('R1 response:', response);
            $('#r1Progress').css('width', '100%').text('100%').removeClass('progress-bar-animated');
            $('#r1StatusText').html('<span class="text-success"><i class="bi bi-check-circle"></i> Completed!</span>');

            // Show result summary
            setTimeout(function() {
                const result = response.result;
                const similarity = (result.similarity_score * 100).toFixed(1);
                const verdict = result.verdict;

                $('#r1StatusText').html(`
                    <div class="alert alert-success mt-2">
                        <strong>Verdict:</strong> ${verdict}<br>
                        <strong>Similarity:</strong> ${similarity}%
                    </div>
                `);

                btn.prop('disabled', false);
                checkAllModulesComplete();
            }, 500);
        },
        error: function(xhr) {
            console.error('R1 error:', xhr);
            $('#r1Progress').removeClass('progress-bar-animated').addClass('bg-danger');
            $('#r1StatusText').html('<span class="text-danger"><i class="bi bi-x-circle"></i> Failed: ' +
                (xhr.responseJSON?.error || 'Unknown error') + '</span>');
            btn.prop('disabled', false);
        }
    });
});

// R2: Transcription
$('#runR2Btn').on('click', function() {
    console.log('=== R2 BUTTON CLICKED ===');
    alert('R2 button clicked! Check console for details.');

    if (!initializeIndividualSession()) {
        console.error('Session initialization failed');
        alert('Session initialization failed! Check console.');
        return;
    }

    console.log('Session initialized successfully');

    const btn = $(this);
    const noisyMode = $('#r2NoisyMode').is(':checked');

    btn.prop('disabled', true);
    $('#r2Status').show();
    $('#r2Progress').css('width', '10%').text('10%');
    $('#r2StatusText').text('Initializing...');

    const requestData = {
        module: 'r2',
        case_id: currentCaseId,
        audio_path: audioPath,
        noisy: noisyMode
    };

    console.log('Sending R2 request:', requestData);

    $.ajax({
        url: '/api/run-module',
        type: 'POST',
        contentType: 'application/json',
        data: JSON.stringify(requestData),
        success: function(response) {
            console.log('R2 response:', response);
            $('#r2Progress').css('width', '100%').text('100%').removeClass('progress-bar-animated');
            $('#r2StatusText').html('<span class="text-success"><i class="bi bi-check-circle"></i> Completed!</span>');

            // Show result summary
            setTimeout(function() {
                const result = response.result;
                const text = result.transcription || 'No transcription available';
                const confidence = ((result.confidence || 0) * 100).toFixed(1);

                $('#r2StatusText').html(`
                    <div class="alert alert-info mt-2">
                        <strong>Confidence:</strong> ${confidence}%<br>
                        <strong>Text:</strong> ${text.substring(0, 100)}${text.length > 100 ? '...' : ''}
                    </div>
                `);

                btn.prop('disabled', false);
                checkAllModulesComplete();
            }, 500);
        },
        error: function(xhr) {
            console.error('R2 error:', xhr);
            $('#r2Progress').removeClass('progress-bar-animated').addClass('bg-danger');
            $('#r2StatusText').html('<span class="text-danger"><i class="bi bi-x-circle"></i> Failed: ' +
                (xhr.responseJSON?.error || 'Unknown error') + '</span>');
            btn.prop('disabled', false);
        }
    });
});

// R3: Tampering Detection
$('#runR3Btn').on('click', function() {
    console.log('R3 button clicked');

    if (!initializeIndividualSession()) {
        console.error('Session initialization failed');
        return;
    }

    const btn = $(this);
    btn.prop('disabled', true);
    $('#r3Status').show();
    $('#r3Progress').css('width', '10%').text('10%');
    $('#r3StatusText').text('Initializing...');

    const requestData = {
        module: 'r3',
        case_id: currentCaseId,
        audio_path: audioPath
    };

    console.log('Sending R3 request:', requestData);

    $.ajax({
        url: '/api/run-module',
        type: 'POST',
        contentType: 'application/json',
        data: JSON.stringify(requestData),
        success: function(response) {
            console.log('R3 response:', response);
            $('#r3Progress').css('width', '100%').text('100%').removeClass('progress-bar-animated');
            $('#r3StatusText').html('<span class="text-success"><i class="bi bi-check-circle"></i> Completed!</span>');

            // Show result summary
            setTimeout(function() {
                const result = response.result;
                const verdict = result.verdict || 'UNKNOWN';
                const tamperedPct = ((result.tampered_percentage || 0) * 100).toFixed(1);

                $('#r3StatusText').html(`
                    <div class="alert alert-warning mt-2">
                        <strong>Verdict:</strong> ${verdict}<br>
                        <strong>Tampered:</strong> ${tamperedPct}%
                    </div>
                `);

                btn.prop('disabled', false);
                checkAllModulesComplete();
            }, 500);
        },
        error: function(xhr) {
            console.error('R3 error:', xhr);
            $('#r3Progress').removeClass('progress-bar-animated').addClass('bg-danger');
            $('#r3StatusText').html('<span class="text-danger"><i class="bi bi-x-circle"></i> Failed: ' +
                (xhr.responseJSON?.error || 'Unknown error') + '</span>');
            btn.prop('disabled', false);
        }
    });
});

// R4: Report Generation
$('#runR4Btn').on('click', function() {
    console.log('R4 button clicked');

    if (!initializeIndividualSession()) {
        console.error('Session initialization failed');
        return;
    }

    const btn = $(this);
    const quickMode = $('#r4QuickMode').is(':checked');

    btn.prop('disabled', true);
    $('#r4Status').show();
    $('#r4Progress').css('width', '10%').text('10%');
    $('#r4StatusText').text('Generating report...');

    const requestData = {
        module: 'r4',
        case_id: currentCaseId,
        quick_mode: quickMode
    };

    console.log('Sending R4 request:', requestData);

    $.ajax({
        url: '/api/run-module',
        type: 'POST',
        contentType: 'application/json',
        data: JSON.stringify(requestData),
        success: function(response) {
            console.log('R4 response:', response);
            $('#r4Progress').css('width', '100%').text('100%').removeClass('progress-bar-animated');
            $('#r4StatusText').html('<span class="text-success"><i class="bi bi-check-circle"></i> Report Generated!</span>');

            // Show result summary
            setTimeout(function() {
                $('#r4StatusText').html(`
                    <div class="alert alert-success mt-2">
                        <i class="bi bi-check-circle"></i> Report generated successfully!<br>
                        <small>Available formats: JSON, TXT, PDF</small>
                    </div>
                `);

                btn.prop('disabled', false);
                checkAllModulesComplete();
            }, 500);
        },
        error: function(xhr) {
            console.error('R4 error:', xhr);
            $('#r4Progress').removeClass('progress-bar-animated').addClass('bg-danger');
            $('#r4StatusText').html('<span class="text-danger"><i class="bi bi-x-circle"></i> Failed: ' +
                (xhr.responseJSON?.error || 'Unknown error') + '</span>');
            btn.prop('disabled', false);
        }
    });
});

// Check if all modules are complete and show view results button
function checkAllModulesComplete() {
    const r1Complete = $('#r1StatusText').text().includes('Completed');
    const r2Complete = $('#r2StatusText').text().includes('Completed');
    const r3Complete = $('#r3StatusText').text().includes('Completed');
    const r4Complete = $('#r4StatusText').text().includes('Report Generated');
    
    if (r1Complete && r2Complete && r3Complete && r4Complete) {
        $('#viewResultsBtn').show();
    }
}

// View results button
$('#viewResultsBtn').on('click', function() {
    if (currentCaseId) {
        window.location.href = `/results?case_id=${currentCaseId}`;
    }
});

