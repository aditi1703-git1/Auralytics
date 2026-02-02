"""
Auralytics Web UI
Flask-based web interface for forensic audio analysis
"""

import os
import sys
from pathlib import Path
from datetime import datetime
import json
import threading
import uuid
import numpy as np

from flask import Flask, render_template, request, jsonify, send_file, send_from_directory, session
from werkzeug.utils import secure_filename
import secrets

# Add parent directory to path
sys.path.append(str(Path(__file__).parent))

from core.auralytics_core import AuralyticsCore
from config import SYSTEM_METADATA, GRANITE_CONFIG, WATSONX_GOVERNANCE_CONFIG
from utils.logging_utils import setup_logger


# ============================================================================
# JSON Serialization Helper
# ============================================================================
def make_json_safe(data):
    """Recursively convert numpy types to native Python types for JSON serialization."""
    if isinstance(data, dict):
        return {k: make_json_safe(v) for k, v in data.items()}
    elif isinstance(data, list):
        return [make_json_safe(v) for v in data]
            elif isinstance(data, (np.bool_,)):
                return bool(data)
    elif isinstance(data, (np.integer, np.int32, np.int64)):
        return int(data)
    elif isinstance(data, (np.floating, np.float32, np.float64)):
        return float(data)
    elif isinstance(data, np.ndarray):
        return data.tolist()
    else:
        return data

# Initialize Flask app
app = Flask(__name__)
app.secret_key = secrets.token_hex(32)
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024  # 100MB max file size

# Configuration
UPLOAD_FOLDER = Path('uploads')
UPLOAD_FOLDER.mkdir(exist_ok=True)
ALLOWED_EXTENSIONS = {'wav', 'mp3', 'flac', 'ogg', 'm4a', 'aac'}

# Store analysis jobs
analysis_jobs = {}

logger = setup_logger("WebUI")


def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def get_ibm_service_status():
    """Get IBM service status"""
    stt_enabled = bool(os.getenv("IBM_STT_API_KEY") and os.getenv("IBM_STT_URL"))
    granite_enabled = bool(GRANITE_CONFIG["api_endpoint"] and GRANITE_CONFIG["api_key"] and GRANITE_CONFIG["project_id"])
    gov_enabled = bool(WATSONX_GOVERNANCE_CONFIG["api_endpoint"] and WATSONX_GOVERNANCE_CONFIG["api_key"])
    
    return {
        "speech_to_text": stt_enabled,
        "granite_ai": granite_enabled,
        "governance": gov_enabled
    }


def run_analysis_async(job_id, audio_path, reference_path, case_id, options):
    """Run analysis in background thread"""
    try:
        logger.info(f"=== ANALYSIS THREAD STARTED ===")
        logger.info(f"Job ID: {job_id}")
        logger.info(f"Case ID: {case_id}")
        logger.info(f"Audio path: {audio_path}")
        logger.info(f"Reference path: {reference_path}")
        logger.info(f"Options: {options}")
        logger.info(f"Job exists in analysis_jobs: {job_id in analysis_jobs}")

        if job_id not in analysis_jobs:
            logger.error(f"CRITICAL: Job {job_id} not found in analysis_jobs at thread start!")
            return

        analysis_jobs[job_id]['status'] = 'running'
        analysis_jobs[job_id]['progress'] = 10
        logger.info(f"Starting analysis for job {job_id}, case {case_id}")

        # Initialize core
        logger.info(f"Initializing AuralyticsCore for case {case_id}")
        core = AuralyticsCore(case_id=case_id)
        analysis_jobs[job_id]['progress'] = 20
        logger.info(f"Core initialized, progress: 20%")

        # Ingest audio (skip preprocessing to avoid hanging at 20%)
        logger.info(f"Ingesting audio: {audio_path}")
        logger.info(f"Skipping preprocessing to avoid delays...")
        core.ingest_audio(str(audio_path), preprocess=False)  # Changed to False
        analysis_jobs[job_id]['progress'] = 30
        logger.info(f"Audio ingested successfully (no preprocessing), progress: 30%")

        results = {}

        # Speaker verification
        if not options.get('skip_speaker_verification') and reference_path:
            logger.info(f"Running speaker verification with reference: {reference_path}")
            r1_result = core.run_speaker_verification(str(reference_path))
            results['speaker_verification'] = r1_result
            analysis_jobs[job_id]['progress'] = 50
            logger.info(f"Speaker verification complete, progress: 50%")
        else:
            logger.info("Skipping speaker verification")
            analysis_jobs[job_id]['progress'] = 50

        # Transcription
        if not options.get('skip_transcription'):
            logger.info(f"Running transcription (noisy={options.get('noisy', False)})")
            r2_result = core.run_transcription(noisy=options.get('noisy', False))
            results['transcription'] = r2_result
            analysis_jobs[job_id]['progress'] = 70
            logger.info(f"Transcription complete, progress: 70%")
        else:
            logger.info("Skipping transcription")
            analysis_jobs[job_id]['progress'] = 70

        # Tampering detection
        if not options.get('skip_tampering'):
            logger.info("Running tampering detection")
            r3_result = core.run_tampering_detection()
            results['tampering_detection'] = r3_result
            analysis_jobs[job_id]['progress'] = 85
            logger.info(f"Tampering detection complete, progress: 85%")
        else:
            logger.info("Skipping tampering detection")
            analysis_jobs[job_id]['progress'] = 85

        # Generate report
        logger.info("Generating forensic report")
        analysis_jobs[job_id]['progress'] = 90
        logger.info(f"Starting report generation, progress: 90%")

        skip_ai = options.get('quick_mode', False)
        if skip_ai:
            logger.info("Quick Mode enabled - skipping AI explanation")

        report_result = core.generate_report(
            output_format="all",
            skip_ai_explanation=skip_ai
        )
        results['report'] = report_result
        analysis_jobs[job_id]['progress'] = 100
        logger.info(f"Report generated, progress: 100%")

        # Store results
        analysis_jobs[job_id]['status'] = 'completed'
        analysis_jobs[job_id]['results'] = results
        analysis_jobs[job_id]['case_id'] = case_id
        analysis_jobs[job_id]['completed_at'] = datetime.now().isoformat()
        logger.info(f"Analysis completed successfully for job {job_id}")

    except Exception as e:
        import traceback
        error_msg = f"Analysis failed for job {job_id}: {str(e)}\n{traceback.format_exc()}"
        logger.error(error_msg)

        # Make sure job still exists before updating
        if job_id in analysis_jobs:
            analysis_jobs[job_id]['status'] = 'failed'
            analysis_jobs[job_id]['error'] = str(e)
            analysis_jobs[job_id]['error_traceback'] = traceback.format_exc()
            analysis_jobs[job_id]['progress'] = 0
        else:
            logger.error(f"Job {job_id} disappeared from analysis_jobs!")


@app.route('/')
def index():
    """Main page"""
    return render_template('index.html', 
                         system_info=SYSTEM_METADATA,
                         ibm_status=get_ibm_service_status())


@app.route('/api/status')
def api_status():
    """Get system status"""
    return jsonify({
        'system': SYSTEM_METADATA,
        'ibm_services': get_ibm_service_status(),
        'active_jobs': len([j for j in analysis_jobs.values() if j['status'] == 'running'])
    })


@app.route('/api/upload', methods=['POST'])
def upload_file():
    """Upload audio files"""
    try:
        # Check if files are present
        if 'evidence' not in request.files:
            return jsonify({'error': 'No evidence file provided'}), 400
        
        evidence_file = request.files['evidence']
        reference_file = request.files.get('reference')
        
        if evidence_file.filename == '':
            return jsonify({'error': 'No evidence file selected'}), 400
        
        if not allowed_file(evidence_file.filename):
            return jsonify({'error': 'Invalid file type for evidence'}), 400
        
        # Save evidence file
        evidence_filename = secure_filename(evidence_file.filename)
        evidence_path = UPLOAD_FOLDER / f"{uuid.uuid4()}_{evidence_filename}"
        evidence_file.save(str(evidence_path))
        
        # Save reference file if provided
        reference_path = None
        if reference_file and reference_file.filename != '':
            if not allowed_file(reference_file.filename):
                return jsonify({'error': 'Invalid file type for reference'}), 400
            reference_filename = secure_filename(reference_file.filename)
            reference_path = UPLOAD_FOLDER / f"{uuid.uuid4()}_{reference_filename}"
            reference_file.save(str(reference_path))
        
        return jsonify({
            'success': True,
            'evidence_path': str(evidence_path),
            'reference_path': str(reference_path) if reference_path else None
        })
    
    except Exception as e:
        logger.error(f"Upload failed: {str(e)}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/analyze', methods=['POST'])
def start_analysis():
    """Start forensic analysis"""
    try:
        data = request.json
        logger.info(f"=== NEW ANALYSIS REQUEST ===")
        logger.info(f"Request data: {data}")

        evidence_path = data.get('evidence_path')
        reference_path = data.get('reference_path')
        case_id = data.get('case_id', f"CASE_{datetime.now().strftime('%Y%m%d_%H%M%S')}")

        options = {
            'skip_speaker_verification': data.get('skip_speaker_verification', False),
            'skip_transcription': data.get('skip_transcription', False),
            'skip_tampering': data.get('skip_tampering', False),
            'noisy': data.get('noisy', False)
        }

        # Create job
        job_id = str(uuid.uuid4())
        logger.info(f"Created job ID: {job_id}")

        analysis_jobs[job_id] = {
            'id': job_id,
            'status': 'queued',
            'progress': 0,
            'created_at': datetime.now().isoformat(),
            'case_id': case_id
        }
        logger.info(f"Job {job_id} added to analysis_jobs. Total jobs: {len(analysis_jobs)}")

        # Start analysis in background
        thread = threading.Thread(
            target=run_analysis_async,
            args=(job_id, evidence_path, reference_path, case_id, options)
        )
        thread.daemon = True
        thread.start()
        logger.info(f"Background thread started for job {job_id}")

        return jsonify({
            'success': True,
            'job_id': job_id,
            'case_id': case_id
        })
    
    except Exception as e:
        logger.error(f"Analysis start failed: {str(e)}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/job/<job_id>')
def get_job_status(job_id):
    """Get job status"""
    logger.debug(f"Job status request for: {job_id}")
    logger.debug(f"Current jobs in analysis_jobs: {list(analysis_jobs.keys())}")

    if job_id not in analysis_jobs:
        logger.warning(f"Job {job_id} not found! Available jobs: {list(analysis_jobs.keys())}")
        return jsonify({'error': 'Job not found'}), 404

    job = analysis_jobs[job_id]
    logger.debug(f"Job {job_id} status: {job.get('status')}, progress: {job.get('progress')}%")

    # ✅ Convert all NumPy types to JSON-safe Python types
    safe_job = make_json_safe(job)
    return jsonify(safe_job)


@app.route('/api/results/<job_id>')
def get_results(job_id):
    """Get analysis results"""
    if job_id not in analysis_jobs:
        return jsonify({'error': 'Job not found'}), 404

    job = analysis_jobs[job_id]

    if job['status'] != 'completed':
        return jsonify({'error': 'Analysis not completed'}), 400

    # ✅ Convert all NumPy types to JSON-safe Python types
    safe_results = make_json_safe(job['results'])
    return jsonify(safe_results)


@app.route('/api/report/<case_id>/<format>')
def download_report(case_id, format):
    """Download report file"""
    try:
        reports_dir = Path('outputs/reports')
        
        if format == 'json':
            filename = f"{case_id}_report.json"
        elif format == 'txt':
            filename = f"{case_id}_report.txt"
        elif format == 'pdf':
            filename = f"{case_id}_report.pdf"
        else:
            return jsonify({'error': 'Invalid format'}), 400
        
        file_path = reports_dir / filename
        
        if not file_path.exists():
            return jsonify({'error': 'Report not found'}), 404
        
        return send_file(file_path, as_attachment=True)
    
    except Exception as e:
        logger.error(f"Report download failed: {str(e)}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/graph/<case_id>')
def get_graph(case_id):
    """Get tampering timeline graph"""
    try:
        graphs_dir = Path('outputs/graphs')
        graph_path = graphs_dir / f"{case_id}_tampering_timeline.png"

        if not graph_path.exists():
            return jsonify({'error': 'Graph not found'}), 404

        return send_file(graph_path, mimetype='image/png')

    except Exception as e:
        logger.error(f"Graph retrieval failed: {str(e)}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/run-module', methods=['POST'])
def run_individual_module():
    """Run individual module (R1, R2, R3, or R4)"""
    try:
        data = request.get_json()
        logger.info(f"=== Individual Module Request ===")
        logger.info(f"Request data: {data}")

        module = data.get('module')
        case_id = data.get('case_id')
        audio_path = data.get('audio_path')
        reference_path = data.get('reference_path')
        noisy = data.get('noisy', False)
        quick_mode = data.get('quick_mode', True)

        logger.info(f"Module: {module}, Case ID: {case_id}")
        logger.info(f"Audio path: {audio_path}")
        logger.info(f"Reference path: {reference_path}")

        if not module or not case_id:
            logger.error("Missing required parameters")
            return jsonify({'error': 'Missing required parameters: module and case_id are required'}), 400

        if not audio_path:
            logger.error("Missing audio_path")
            return jsonify({'error': 'Missing audio_path parameter'}), 400

        logger.info(f"🚀 Running individual module {module.upper()} for case {case_id}")

        # Initialize core
        logger.info(f"Initializing AuralyticsCore...")
        core = AuralyticsCore(case_id=case_id)
        logger.info(f"✅ Core initialized")

        # Ingest audio (WITHOUT preprocessing to avoid hanging)
        logger.info(f"Ingesting audio: {audio_path}")
        logger.info(f"Skipping preprocessing to avoid delays...")
        core.ingest_audio(str(audio_path), preprocess=False)  # Changed to False
        logger.info(f"Audio ingested successfully (no preprocessing)")

        result = None

        # Run the requested module
        if module == 'r1':
            if not reference_path:
                logger.error("Reference path required for R1")
                return jsonify({'error': 'Reference audio required for R1'}), 400
            logger.info(f"▶️  Running R1: Speaker Verification")
            logger.info(f"Reference audio: {reference_path}")
            result = core.run_speaker_verification(str(reference_path))
            logger.info(f"✅ R1 completed: {result}")

        elif module == 'r2':
            logger.info(f"▶️  Running R2: Transcription (noisy={noisy})")
            result = core.run_transcription(noisy=noisy)
            logger.info(f"✅ R2 completed")

        elif module == 'r3':
            logger.info(f"▶️  Running R3: Tampering Detection")
            result = core.run_tampering_detection()
            logger.info(f"✅ R3 completed")

        elif module == 'r4':
            logger.info(f"▶️  Running R4: Report Generation (quick_mode={quick_mode})")
            result = core.generate_report(
                output_format="all",
                skip_ai_explanation=quick_mode
            )
            logger.info(f"✅ R4 completed")

        else:
            logger.error(f"Unknown module: {module}")
            return jsonify({'error': f'Unknown module: {module}'}), 400

        logger.info(f"🎉 Module {module.upper()} completed successfully!")

        response = {
            'status': 'success',
            'module': module,
            'case_id': case_id,
            'result': result
        }
        logger.info(f"Sending response: {response}")

        # ✅ Convert all NumPy types to JSON-safe Python types
        safe_response = make_json_safe(response)
        return jsonify(safe_response)

    except Exception as e:
        import traceback
        error_msg = f"❌ Module execution failed: {str(e)}"
        logger.error(error_msg)
        logger.error(traceback.format_exc())
        return jsonify({'error': str(e), 'traceback': traceback.format_exc()}), 500


@app.route('/test')
def test_page():
    """Test page to verify server is working"""
    return render_template('test.html')


@app.route('/analyze')
def analyze_page():
    """Analysis page"""
    return render_template('analyze.html',
                         system_info=SYSTEM_METADATA,
                         ibm_status=get_ibm_service_status())


@app.route('/results')
def results_page():
    """Results page"""
    return render_template('results.html',
                         system_info=SYSTEM_METADATA)


@app.route('/history')
def history_page():
    """Analysis history page"""
    jobs = sorted(analysis_jobs.values(), 
                 key=lambda x: x.get('created_at', ''), 
                 reverse=True)
    return render_template('history.html',
                         system_info=SYSTEM_METADATA,
                         jobs=jobs)


if __name__ == '__main__':
    print(f"""
    {'=' * 80}
    
      █████╗ ██╗   ██╗██████╗  █████╗ ██╗  ██╗   ██╗████████╗██╗ ██████╗███╗   ██╗
     ██╔══██╗██║   ██║██╔══██╗██╔══██╗██║  ╚██╗ ██╔╝╚══██╔══╝██║██╔════╝████╗  ██║
     ███████║██║   ██║██████╔╝███████║██║   ╚████╔╝    ██║   ██║██║     ██╔██╗ ██║
     ██╔══██║██║   ██║██╔══██╗██╔══██║██║    ╚██╔╝     ██║   ██║██║     ██║╚██╗██║
     ██║  ██║╚██████╔╝██║  ██║██║  ██║███████╗██║      ██║   ██║╚██████╗██║ ╚████║
     ╚═╝  ╚═╝ ╚═════╝ ╚═╝  ╚═╝╚═╝  ╚═╝╚══════╝╚═╝      ╚═╝   ╚═╝ ╚═════╝╚═╝  ╚═══╝
    
    {SYSTEM_METADATA['description']}
    Version: {SYSTEM_METADATA['version']}
    
    {'=' * 80}
    
    🌐 Web UI Starting...
    📍 Access at: http://localhost:5000
    
    IBM Services Status:
    """)
    
    status = get_ibm_service_status()
    print(f"   {'✅' if status['speech_to_text'] else '⚠️ '} IBM Speech-to-Text")
    print(f"   {'✅' if status['granite_ai'] else '⚠️ '} IBM Granite AI")
    print(f"   {'✅' if status['governance'] else '⚠️ '} IBM Watsonx.governance")
    print(f"\n{'=' * 80}\n")
     
    # Disable auto-reloader to prevent analysis_jobs from being cleared
    # use_reloader=False keeps the in-memory job dictionary intact
    # Try port 5000 first, fallback to 5001 if in use
    import socket
    def is_port_in_use(port):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            return s.connect_ex(('localhost', port)) == 0
    
    port = 5000 if not is_port_in_use(5000) else 5001
    print(f"🚀 Starting server on port {port}")
    app.run(debug=True, host='0.0.0.0', port=port, use_reloader=False)

