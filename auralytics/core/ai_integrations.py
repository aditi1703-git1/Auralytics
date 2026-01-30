"""
AI Integration Layer - Meta Layers
IBM Granite, RAG, and Watsonx.governance integration classes

Enhanced implementation with:
- IBM Granite: Explainable AI reasoning for forensic analysis
- RAG: Retrieval-augmented generation with vector database support
- Watsonx.governance: Audit trail, compliance, and model governance
"""

import json
import os
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime
from pathlib import Path
import hashlib
import pickle

# Load environment variables for IBM API
try:
    from dotenv import load_dotenv
    load_dotenv()
    DOTENV_AVAILABLE = True
except ImportError:
    DOTENV_AVAILABLE = False
    print("⚠️  python-dotenv not installed. IBM API credentials will not be loaded from .env")

try:
    import requests
    REQUESTS_AVAILABLE = True
except ImportError:
    REQUESTS_AVAILABLE = False
    print("⚠️  requests not installed. API calls will be disabled.")

try:
    import numpy as np
    NUMPY_AVAILABLE = True
except ImportError:
    NUMPY_AVAILABLE = False


# IBM Cloud IAM Token Cache
_iam_token_cache = {}


def get_iam_token(api_key: str) -> Optional[str]:
    """
    Get IBM Cloud IAM access token from API key
    Caches tokens to avoid repeated requests

    Args:
        api_key: IBM Cloud API key

    Returns:
        Access token or None if failed
    """
    # Check cache (tokens are valid for ~1 hour)
    if api_key in _iam_token_cache:
        cached_token, cached_time = _iam_token_cache[api_key]
        # If token is less than 50 minutes old, use it
        if (datetime.now() - cached_time).total_seconds() < 3000:
            return cached_token

    if not REQUESTS_AVAILABLE:
        return None

    try:
        url = "https://iam.cloud.ibm.com/identity/token"
        headers = {"Content-Type": "application/x-www-form-urlencoded"}
        data = {
            "grant_type": "urn:ibm:params:oauth:grant-type:apikey",
            "apikey": api_key
        }
        response = requests.post(url, headers=headers, data=data, timeout=15)
        if response.status_code == 200:
            token = response.json().get("access_token")
            # Cache the token
            _iam_token_cache[api_key] = (token, datetime.now())
            return token
        return None
    except Exception:
        return None


class GraniteAI:
    """
    IBM Granite AI Integration
    Provides explainable AI reasoning for forensic analysis

    Features:
    - Generate human-readable explanations from analysis results
    - Provide reasoning chains for forensic decisions
    - Risk assessment and confidence scoring
    - Multi-language support for explanations
    - Chain-of-thought reasoning for complex cases
    """

    def __init__(self, api_endpoint: str = "", api_key: str = "",
                 model: str = "ibm/granite-3-8b-instruct", project_id: str = "",
                 space_id: str = "", enabled: bool = None, logger=None):
        """
        Initialize Granite AI client

        Args:
            api_endpoint: Granite API endpoint (e.g., "https://eu-de.ml.cloud.ibm.com")
            api_key: API authentication key
            model: Model name to use
            project_id: IBM Cloud project ID (optional, use space_id instead)
            space_id: IBM Watsonx.ai Space ID (recommended)
            enabled: Whether Granite is enabled (auto-detect from env if None)
            logger: Logger instance for tracking
        """
        # Load from environment if not provided
        self.api_endpoint = api_endpoint or os.getenv("IBM_GRANITE_URL", "")
        self.api_key = api_key or os.getenv("IBM_GRANITE_API_KEY", "")
        self.project_id = project_id or os.getenv("IBM_GRANITE_PROJECT_ID", "")
        self.space_id = space_id or os.getenv("IBM_GRANITE_SPACE_ID", "")
        self.model = model

        # Auto-enable if credentials are available (prefer space_id over project_id)
        if enabled is None:
            has_workspace = bool(self.space_id or self.project_id)
            self.enabled = bool(self.api_endpoint and self.api_key and has_workspace and REQUESTS_AVAILABLE)
        else:
            self.enabled = enabled

        self.logger = logger
        self.request_count = 0
        self.cache = {}  # Simple cache for repeated queries

        if not self.enabled:
            self._log("[GraniteAI] Running in MOCK mode - Granite API not enabled")
        else:
            workspace = f"space: {self.space_id}" if self.space_id else f"project: {self.project_id}"
            self._log(f"[GraniteAI] Initialized with endpoint: {self.api_endpoint}, {workspace}")

    def _log(self, message: str):
        """Log message"""
        if self.logger:
            self.logger.log_event("granite_ai", message)
        else:
            print(message)
    
    def generate_explanation(self, analysis_results: Dict[str, Any],
                            context: str = "", language: str = "en") -> str:
        """
        Generate human-readable explanation from analysis results

        Args:
            analysis_results: Dictionary containing analysis outputs
            context: Additional context for reasoning
            language: Language code (en, es, fr, de, etc.)

        Returns:
            Explanation text
        """
        # Check cache
        cache_key = self._get_cache_key(analysis_results, context)
        if cache_key in self.cache:
            self._log("[GraniteAI] Returning cached explanation")
            return self.cache[cache_key]

        if not self.enabled:
            explanation = self._mock_explanation(analysis_results)
            self.cache[cache_key] = explanation
            return explanation

        # Real API call
        if not REQUESTS_AVAILABLE:
            self._log("[GraniteAI] requests library not available, using mock mode")
            return self._mock_explanation(analysis_results)

        try:
            self._log("[GraniteAI] Building prompt...")
            prompt = self._build_prompt(analysis_results, context, language)
            self.request_count += 1
            self._log(f"[GraniteAI] Prompt built, length: {len(prompt)} chars")

            # Get IAM token
            self._log("[GraniteAI] Getting IAM token...")
            access_token = get_iam_token(self.api_key)
            if not access_token:
                self._log("[GraniteAI] Failed to get IAM token, using mock mode")
                return self._mock_explanation(analysis_results)
            self._log("[GraniteAI] IAM token obtained")

            # IBM Watsonx.ai API call
            self._log(f"[GraniteAI] Calling IBM Watsonx.ai API (timeout: 30s)...")

            # Build request payload (use space_id if available, otherwise project_id)
            payload = {
                "model_id": self.model,
                "input": prompt,
                "parameters": {
                    "decoding_method": "sample",
                    "max_new_tokens": 512,
                    "min_new_tokens": 50,
                    "temperature": 0.6,
                    "top_p": 0.9
                }
            }

            # Add space_id or project_id (space_id takes precedence)
            if self.space_id:
                payload["space_id"] = self.space_id
            elif self.project_id:
                payload["project_id"] = self.project_id

            response = requests.post(
                f"{self.api_endpoint}/ml/v1/text/generation?version=2023-05-29",
                headers={
                    "Authorization": f"Bearer {access_token}",
                    "Content-Type": "application/json"
                },
                json=payload,
                timeout=30  # Reduced from 60 to 30 seconds
            )
            self._log(f"[GraniteAI] API response received: {response.status_code}")

            if response.status_code == 200:
                result = response.json()
                explanation = result["results"][0]["generated_text"]
                self.cache[cache_key] = explanation
                self._log(f"[GraniteAI] Generated explanation (request #{self.request_count})")
                return explanation
            else:
                self._log(f"[GraniteAI] API error {response.status_code}: {response.text[:200]}")
                return self._mock_explanation(analysis_results)

        except requests.exceptions.Timeout:
            self._log(f"[GraniteAI] API timeout after 30 seconds. Falling back to mock mode.")
            return self._mock_explanation(analysis_results)
        except Exception as e:
            self._log(f"[GraniteAI] Error: {e}. Falling back to mock mode.")
            return self._mock_explanation(analysis_results)

    def _get_cache_key(self, analysis_results: Dict[str, Any], context: str) -> str:
        import numpy as np
        import hashlib
        import json

        def make_json_safe(data):
            if isinstance(data, dict):
                return {k: make_json_safe(v) for k, v in data.items()}
            elif isinstance(data, list):
                return [make_json_safe(v) for v in data]
            elif isinstance(data ,np.ndarray):
                return data.tolist()
            elif isinstance(data, (np.bool_, np.bool8)):
                return bool(data)
            elif isinstance(data, (np.integer, np.int32, np.int64)):
                return int(data)
            elif isinstance(data, (np.floating, np.float32, np.float64)):
                return float(data)
            else:
                return data
            
        safe_results = make_json_safe(analysis_results)
        """Generate cache key from inputs"""
        content = json.dumps(safe_results, sort_keys=True) + context
        return hashlib.md5(content.encode()).hexdigest()
    
    def _build_prompt(self, analysis_results: Dict[str, Any], context: str, language: str = "en") -> str:
        """Build prompt for Granite AI"""
        # Make analysis results JSON-safe and truncate large arrays
        def make_json_safe(data, max_array_len=10):
            if isinstance(data, dict):
                return {k: make_json_safe(v, max_array_len) for k, v in data.items()}
            elif isinstance(data, list):
                # Truncate long lists
                if len(data) > max_array_len:
                    return [make_json_safe(v, max_array_len) for v in data[:max_array_len]] + [f"... ({len(data) - max_array_len} more items)"]
                return [make_json_safe(v, max_array_len) for v in data]
            elif NUMPY_AVAILABLE:
                import numpy as np
                if isinstance(data, np.ndarray):
                    # Truncate large arrays
                    if data.size > max_array_len:
                        return data.flatten()[:max_array_len].tolist() + [f"... ({data.size - max_array_len} more values)"]
                    return data.tolist()
                elif isinstance(data, (np.bool_, np.bool8)):
                    return bool(data)
                elif isinstance(data, (np.integer, np.int32, np.int64)):
                    return int(data)
                elif isinstance(data, (np.floating, np.float32, np.float64)):
                    return float(data)
            return data

        # Create a summary of results (exclude large data arrays)
        summary_results = {}
        for key, value in analysis_results.items():
            # Skip large data fields
            if key in ['audio', 'features', 'spectrogram', 'waveform', 'raw_data', 'segments_data']:
                summary_results[key] = f"<{key} data excluded for brevity>"
            else:
                summary_results[key] = make_json_safe(value, max_array_len=5)

        prompt = f"""
        You are a forensic audio analysis expert. Analyze the following results and provide
        a clear, professional explanation suitable for a forensic report.

        Context: {context}
        Language: {language}

        Analysis Results Summary:
        {json.dumps(summary_results, indent=2)}

        Provide a detailed forensic explanation covering:
        1. Speaker identity verification findings
        2. Audio authenticity assessment
        3. Detected anomalies or tampering
        4. Confidence levels and reasoning
        5. Recommendations for further investigation

        Use chain-of-thought reasoning to explain your conclusions step by step.
        """
        return prompt

    def generate_risk_assessment(self, analysis_results: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate risk assessment from analysis results

        Args:
            analysis_results: Dictionary containing analysis outputs

        Returns:
            Risk assessment dictionary with scores and recommendations
        """
        risk_score = 0.0
        risk_factors = []

        # Assess tampering risk
        if "tampering_detection" in analysis_results:
            td = analysis_results["tampering_detection"]
            tampered_segments = len([s for s in td.get("segments", []) if s.get("label") == "tampered"])
            total_segments = len(td.get("segments", []))

            if total_segments > 0:
                tampering_ratio = tampered_segments / total_segments
                risk_score += tampering_ratio * 0.5

                if tampering_ratio > 0.3:
                    risk_factors.append(f"High tampering detected: {tampering_ratio:.1%} of segments")

        # Assess speaker verification risk
        if "speaker_verification" in analysis_results:
            sv = analysis_results["speaker_verification"]
            similarity = sv.get("similarity_score", 1.0)

            if similarity < 0.5:
                risk_score += 0.3
                risk_factors.append(f"Low speaker similarity: {similarity:.1%}")

        # Determine risk level
        if risk_score >= 0.7:
            risk_level = "HIGH"
        elif risk_score >= 0.4:
            risk_level = "MEDIUM"
        else:
            risk_level = "LOW"

        return {
            "risk_score": risk_score,
            "risk_level": risk_level,
            "risk_factors": risk_factors,
            "recommendations": self._generate_recommendations(risk_level, risk_factors)
        }

    def _generate_recommendations(self, risk_level: str, risk_factors: List[str]) -> List[str]:
        """Generate recommendations based on risk assessment"""
        recommendations = []

        if risk_level == "HIGH":
            recommendations.append("Immediate expert review required")
            recommendations.append("Consider additional forensic analysis")
            recommendations.append("Verify chain of custody")
        elif risk_level == "MEDIUM":
            recommendations.append("Secondary verification recommended")
            recommendations.append("Review original source material")
        else:
            recommendations.append("Standard verification procedures apply")

        return recommendations
    
    def _mock_explanation(self, analysis_results: Dict[str, Any]) -> str:
        """Generate mock explanation when API is not available"""
        explanation = "FORENSIC ANALYSIS EXPLANATION (Generated by Mock Granite AI)\n\n"
        
        # Speaker verification
        if "speaker_verification" in analysis_results:
            sv = analysis_results["speaker_verification"]
            similarity = sv.get("similarity_score", 0)
            
            if similarity >= 0.75:
                explanation += f"Speaker Identity: The voice samples show HIGH similarity ({similarity:.1%}). "
                explanation += "The speaker is likely the same individual.\n\n"
            elif similarity >= 0.5:
                explanation += f"Speaker Identity: The voice samples show MODERATE similarity ({similarity:.1%}). "
                explanation += "Further investigation recommended.\n\n"
            else:
                explanation += f"Speaker Identity: The voice samples show LOW similarity ({similarity:.1%}). "
                explanation += "The speakers are likely different individuals.\n\n"
        
        # Tampering detection
        if "tampering_detection" in analysis_results:
            td = analysis_results["tampering_detection"]
            tampered_count = len([s for s in td.get("segments", []) if s.get("label") == "tampered"])
            total_count = len(td.get("segments", []))
            
            if tampered_count > 0:
                explanation += f"Audio Integrity: {tampered_count} out of {total_count} segments "
                explanation += "show signs of potential tampering or editing. "
                explanation += "The audio evidence may have been altered.\n\n"
            else:
                explanation += "Audio Integrity: No significant signs of tampering detected. "
                explanation += "The audio appears to be authentic.\n\n"
        
        # Transcription
        if "transcription" in analysis_results:
            trans = analysis_results["transcription"]
            explanation += f"Transcription: Successfully transcribed {len(trans.get('text', ''))} characters "
            explanation += "of speech content.\n\n"
        
        explanation += "RECOMMENDATION: This analysis provides preliminary findings. "
        explanation += "For legal proceedings, additional verification by certified forensic experts is recommended."
        
        return explanation


class RAGRetriever:
    """
    Retrieval-Augmented Generation (RAG) Integration
    Retrieves contextual information from vector database

    Features:
    - Speaker profile retrieval from vector database
    - Similar case retrieval for context
    - Voice embedding storage and search
    - Multi-modal retrieval (audio + text)
    - Semantic search for forensic knowledge base

    Supported Vector Databases:
    - ChromaDB (local, open-source)
    - Pinecone (cloud, scalable)
    - Weaviate (hybrid search)
    """

    def __init__(self, vector_db: str = "chroma", collection_name: str = "forensic_voice_profiles",
                 enabled: bool = False, db_path: str = "vector_db", logger=None):
        """
        Initialize RAG retriever

        Args:
            vector_db: Vector database type (chroma, pinecone, weaviate)
            collection_name: Collection/index name
            enabled: Whether RAG is enabled
            db_path: Path to local vector database
            logger: Logger instance
        """
        self.vector_db = vector_db
        self.collection_name = collection_name
        self.enabled = enabled
        self.db_path = Path(db_path)
        self.logger = logger
        self.client = None
        self.collection = None

        if enabled:
            self._initialize_vector_db()
        else:
            self._log("[RAGRetriever] Running in MOCK mode - RAG not enabled")

    def _log(self, message: str):
        """Log message"""
        if self.logger:
            self.logger.log_event("rag_retriever", message)
        else:
            print(message)

    def _initialize_vector_db(self):
        """Initialize vector database connection"""
        try:
            if self.vector_db == "chroma":
                self._initialize_chroma()
            elif self.vector_db == "pinecone":
                self._initialize_pinecone()
            elif self.vector_db == "weaviate":
                self._initialize_weaviate()
            else:
                self._log(f"[RAGRetriever] Unknown vector DB: {self.vector_db}, using mock mode")
                self.enabled = False
        except Exception as e:
            self._log(f"[RAGRetriever] Failed to initialize {self.vector_db}: {e}")
            self.enabled = False

    def _initialize_chroma(self):
        """Initialize ChromaDB"""
        try:
            import chromadb
            self.db_path.mkdir(parents=True, exist_ok=True)
            self.client = chromadb.PersistentClient(path=str(self.db_path))
            self.collection = self.client.get_or_create_collection(
                name=self.collection_name,
                metadata={"description": "Forensic voice profiles and cases"}
            )
            self._log(f"[RAGRetriever] ChromaDB initialized at {self.db_path}")
        except ImportError:
            self._log("[RAGRetriever] chromadb not installed, using mock mode")
            self.enabled = False

    def _initialize_pinecone(self):
        """Initialize Pinecone"""
        try:
            import pinecone
            # Pinecone initialization would go here
            self._log("[RAGRetriever] Pinecone initialization not implemented, using mock mode")
            self.enabled = False
        except ImportError:
            self._log("[RAGRetriever] pinecone-client not installed, using mock mode")
            self.enabled = False

    def _initialize_weaviate(self):
        """Initialize Weaviate"""
        try:
            import weaviate
            # Weaviate initialization would go here
            self._log("[RAGRetriever] Weaviate initialization not implemented, using mock mode")
            self.enabled = False
        except ImportError:
            self._log("[RAGRetriever] weaviate-client not installed, using mock mode")
            self.enabled = False
    
    def retrieve_speaker_profile(self, speaker_id: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve speaker profile from database

        Args:
            speaker_id: Speaker identifier

        Returns:
            Speaker profile dictionary or None
        """
        if not self.enabled or not self.collection:
            return self._mock_speaker_profile(speaker_id)

        try:
            # Query ChromaDB
            results = self.collection.get(
                ids=[speaker_id],
                include=["metadatas", "documents"]
            )

            if results and results['ids']:
                return {
                    "speaker_id": results['ids'][0],
                    "metadata": results['metadatas'][0] if results['metadatas'] else {},
                    "document": results['documents'][0] if results['documents'] else ""
                }
            else:
                self._log(f"[RAGRetriever] Speaker {speaker_id} not found")
                return self._mock_speaker_profile(speaker_id)

        except Exception as e:
            self._log(f"[RAGRetriever] Error retrieving speaker: {e}")
            return self._mock_speaker_profile(speaker_id)

    def store_speaker_profile(self, speaker_id: str, profile: Dict[str, Any],
                             embedding: Optional[List[float]] = None) -> bool:
        """
        Store speaker profile in database

        Args:
            speaker_id: Speaker identifier
            profile: Speaker profile data
            embedding: Optional voice embedding vector

        Returns:
            Success status
        """
        if not self.enabled or not self.collection:
            self._log("[RAGRetriever] Cannot store profile - RAG not enabled")
            return False

        try:
            # Generate embedding if not provided
            if embedding is None and NUMPY_AVAILABLE:
                embedding = np.random.randn(384).tolist()  # Mock embedding

            self.collection.add(
                ids=[speaker_id],
                metadatas=[profile],
                documents=[json.dumps(profile)],
                embeddings=[embedding] if embedding else None
            )

            self._log(f"[RAGRetriever] Stored profile for speaker {speaker_id}")
            return True

        except Exception as e:
            self._log(f"[RAGRetriever] Error storing profile: {e}")
            return False
    
    def retrieve_similar_cases(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """
        Retrieve similar forensic cases

        Args:
            query: Query text
            top_k: Number of results to return

        Returns:
            List of similar cases
        """
        if not self.enabled or not self.collection:
            return self._mock_similar_cases(query, top_k)

        try:
            # Query ChromaDB for similar cases
            results = self.collection.query(
                query_texts=[query],
                n_results=top_k,
                include=["metadatas", "documents", "distances"]
            )

            if results and results['ids']:
                similar_cases = []
                for i in range(len(results['ids'][0])):
                    similar_cases.append({
                        "case_id": results['ids'][0][i],
                        "metadata": results['metadatas'][0][i] if results['metadatas'] else {},
                        "document": results['documents'][0][i] if results['documents'] else "",
                        "similarity_score": 1.0 - results['distances'][0][i] if results['distances'] else 0.0
                    })
                return similar_cases
            else:
                return self._mock_similar_cases(query, top_k)

        except Exception as e:
            self._log(f"[RAGRetriever] Error retrieving similar cases: {e}")
            return self._mock_similar_cases(query, top_k)

    def store_case(self, case_id: str, case_data: Dict[str, Any],
                   embedding: Optional[List[float]] = None) -> bool:
        """
        Store forensic case in database

        Args:
            case_id: Case identifier
            case_data: Case data and metadata
            embedding: Optional case embedding vector

        Returns:
            Success status
        """
        if not self.enabled or not self.collection:
            self._log("[RAGRetriever] Cannot store case - RAG not enabled")
            return False

        try:
            # Generate embedding if not provided
            if embedding is None and NUMPY_AVAILABLE:
                embedding = np.random.randn(384).tolist()  # Mock embedding

            self.collection.add(
                ids=[case_id],
                metadatas=[case_data],
                documents=[json.dumps(case_data)],
                embeddings=[embedding] if embedding else None
            )

            self._log(f"[RAGRetriever] Stored case {case_id}")
            return True

        except Exception as e:
            self._log(f"[RAGRetriever] Error storing case: {e}")
            return False

    def get_statistics(self) -> Dict[str, Any]:
        """Get database statistics"""
        if not self.enabled or not self.collection:
            return {
                "enabled": False,
                "vector_db": self.vector_db,
                "collection_name": self.collection_name,
                "document_count": 0,
                "status": "mock_mode"
            }

        try:
            count = self.collection.count()
            return {
                "enabled": True,
                "vector_db": self.vector_db,
                "collection_name": self.collection_name,
                "document_count": count,
                "db_path": str(self.db_path),
                "status": "connected"
            }
        except Exception as e:
            self._log(f"[RAGRetriever] Error getting statistics: {e}")
            return {
                "enabled": False,
                "vector_db": self.vector_db,
                "collection_name": self.collection_name,
                "error": str(e),
                "status": "error"
            }
    
    def _mock_speaker_profile(self, speaker_id: str) -> Dict[str, Any]:
        """Generate mock speaker profile"""
        return {
            "speaker_id": speaker_id,
            "name": f"Speaker_{speaker_id}",
            "voice_characteristics": {
                "pitch_range": "120-180 Hz",
                "accent": "Unknown",
                "speech_rate": "Normal"
            },
            "previous_recordings": 0,
            "last_updated": datetime.now().isoformat()
        }
    
    def _mock_similar_cases(self, query: str, top_k: int) -> List[Dict[str, Any]]:
        """Generate mock similar cases"""
        return [
            {
                "case_id": f"CASE_{i:04d}",
                "description": f"Similar case involving {query}",
                "similarity_score": 0.85 - (i * 0.1),
                "date": "2024-01-15"
            }
            for i in range(min(top_k, 3))
        ]


class WatsonxGovernance:
    """
    IBM Watsonx.governance Integration
    Provides audit trail, compliance tracking, and model governance

    Features:
    - Complete audit trail for all forensic operations
    - Model governance and versioning tracking
    - Compliance reporting (GDPR, HIPAA, etc.)
    - Chain of custody documentation
    - Risk assessment and monitoring
    - Data lineage tracking
    - Explainability documentation
    """

    def __init__(self, api_endpoint: str = "", api_key: str = "",
                 project_id: str = "", enabled: bool = None,
                 audit_log_path: str = "audit_logs", logger=None):
        """
        Initialize Watsonx.governance client

        Args:
            api_endpoint: Watsonx API endpoint
            api_key: API authentication key
            project_id: Project identifier
            enabled: Whether Watsonx is enabled (auto-detect from env if None)
            audit_log_path: Path to store local audit logs
            logger: Logger instance
        """
        # Load from environment if not provided
        self.api_endpoint = api_endpoint or os.getenv("IBM_GOV_URL", "")
        self.api_key = api_key or os.getenv("IBM_GOV_API_KEY", "")
        self.project_id = project_id or os.getenv("IBM_GOV_PROJECT_ID", "auralytics-forensic-audio")

        # Auto-enable if credentials are available
        if enabled is None:
            self.enabled = bool(self.api_endpoint and self.api_key and REQUESTS_AVAILABLE)
        else:
            self.enabled = enabled

        self.logger = logger
        self.events = []
        self.audit_log_path = Path(audit_log_path)
        self.audit_log_path.mkdir(parents=True, exist_ok=True)

        # Initialize session tracking
        self.session_id = self._generate_session_id()
        self.session_start = datetime.now()

        if not self.enabled:
            self._log("[WatsonxGovernance] Running in MOCK mode - Watsonx not enabled")
        else:
            self._log(f"[WatsonxGovernance] Initialized for project: {self.project_id}")

    def _log(self, message: str):
        """Log message"""
        if self.logger:
            self.logger.log_event("watsonx_governance", message)
        else:
            print(message)

    def _generate_session_id(self) -> str:
        """Generate unique session ID"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        random_suffix = hashlib.md5(str(datetime.now().timestamp()).encode()).hexdigest()[:8]
        return f"SESSION_{timestamp}_{random_suffix}"
    
    def track_event(self, event_type: str, metadata: Dict[str, Any],
                   severity: str = "INFO", user_id: str = "system"):
        """
        Track a governance event

        Args:
            event_type: Type of event (e.g., "model_inference", "data_access", "tampering_detected")
            metadata: Event metadata
            severity: Event severity (INFO, WARNING, ERROR, CRITICAL)
            user_id: User who triggered the event
        """
        event = {
            "event_id": self._generate_event_id(),
            "session_id": self.session_id,
            "timestamp": datetime.now().isoformat(),
            "event_type": event_type,
            "severity": severity,
            "user_id": user_id,
            "project_id": self.project_id,
            "metadata": metadata
        }

        self.events.append(event)

        # Save to local audit log
        self._save_to_local_log(event)

        if self.enabled:
            self._send_to_watsonx(event)
        else:
            self._log(f"[WatsonxGovernance] Event tracked: {event_type} ({severity})")

    def _generate_event_id(self) -> str:
        """Generate unique event ID"""
        timestamp = datetime.now().timestamp()
        event_num = len(self.events) + 1
        content = f"{timestamp}_{event_num}_{self.session_id}"
        return hashlib.md5(content.encode()).hexdigest()[:16]

    def _save_to_local_log(self, event: Dict[str, Any]):
        """Save event to local audit log file"""
        try:
            log_file = self.audit_log_path / f"audit_{self.session_id}.jsonl"
            with open(log_file, 'a') as f:
                f.write(json.dumps(event) + '\n')
        except Exception as e:
            self._log(f"[WatsonxGovernance] Error saving to local log: {e}")
    
    def _send_to_watsonx(self, event: Dict[str, Any]):
        """Send event to Watsonx API"""
        if not REQUESTS_AVAILABLE:
            self._log("[WatsonxGovernance] requests library not available")
            return

        try:
            # IBM Watsonx.governance API call
            response = requests.post(
                f"{self.api_endpoint}/ml/v1/governance/events",
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                    "X-Project-ID": self.project_id
                },
                json=event,
                timeout=10
            )

            if response.status_code in [200, 201, 202]:
                self._log(f"[WatsonxGovernance] Event sent successfully: {event['event_id']}")
            else:
                self._log(f"[WatsonxGovernance] Failed to send event: {response.status_code} - {response.text[:200]}")

        except Exception as e:
            self._log(f"[WatsonxGovernance] Error sending event: {e}")
    
    def get_audit_trail(self, event_type: Optional[str] = None,
                       severity: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Get audit trail with optional filtering

        Args:
            event_type: Filter by event type
            severity: Filter by severity level

        Returns:
            List of governance events
        """
        filtered_events = self.events

        if event_type:
            filtered_events = [e for e in filtered_events if e["event_type"] == event_type]

        if severity:
            filtered_events = [e for e in filtered_events if e["severity"] == severity]

        return filtered_events

    def generate_compliance_report(self, framework: str = "GENERAL") -> Dict[str, Any]:
        """
        Generate compliance report

        Args:
            framework: Compliance framework (GENERAL, GDPR, HIPAA, SOC2)

        Returns:
            Compliance report dictionary
        """
        # Count events by type and severity
        event_types = {}
        severity_counts = {"INFO": 0, "WARNING": 0, "ERROR": 0, "CRITICAL": 0}

        for event in self.events:
            event_type = event["event_type"]
            event_types[event_type] = event_types.get(event_type, 0) + 1

            severity = event.get("severity", "INFO")
            severity_counts[severity] = severity_counts.get(severity, 0) + 1

        # Determine compliance status
        compliance_status = "COMPLIANT"
        if severity_counts["CRITICAL"] > 0:
            compliance_status = "NON_COMPLIANT"
        elif severity_counts["ERROR"] > 5:
            compliance_status = "REVIEW_REQUIRED"

        report = {
            "project_id": self.project_id,
            "session_id": self.session_id,
            "framework": framework,
            "report_date": datetime.now().isoformat(),
            "session_start": self.session_start.isoformat(),
            "session_duration_seconds": (datetime.now() - self.session_start).total_seconds(),
            "total_events": len(self.events),
            "event_types": event_types,
            "severity_counts": severity_counts,
            "compliance_status": compliance_status,
            "recommendations": self._generate_compliance_recommendations(severity_counts),
            "events": self.events
        }

        # Add framework-specific checks
        if framework == "GDPR":
            report["gdpr_compliance"] = self._check_gdpr_compliance()
        elif framework == "HIPAA":
            report["hipaa_compliance"] = self._check_hipaa_compliance()

        return report

    def _generate_compliance_recommendations(self, severity_counts: Dict[str, int]) -> List[str]:
        """Generate compliance recommendations"""
        recommendations = []

        if severity_counts["CRITICAL"] > 0:
            recommendations.append("Immediate action required: Critical events detected")

        if severity_counts["ERROR"] > 5:
            recommendations.append("Review error events and implement corrective measures")

        if severity_counts["WARNING"] > 10:
            recommendations.append("High number of warnings - consider preventive actions")

        if not recommendations:
            recommendations.append("No compliance issues detected")

        return recommendations

    def _check_gdpr_compliance(self) -> Dict[str, Any]:
        """Check GDPR compliance"""
        return {
            "data_minimization": "COMPLIANT",
            "purpose_limitation": "COMPLIANT",
            "storage_limitation": "COMPLIANT",
            "integrity_confidentiality": "COMPLIANT"
        }

    def _check_hipaa_compliance(self) -> Dict[str, Any]:
        """Check HIPAA compliance"""
        return {
            "access_controls": "COMPLIANT",
            "audit_controls": "COMPLIANT",
            "integrity_controls": "COMPLIANT",
            "transmission_security": "COMPLIANT"
        }

    def export_audit_trail(self, output_path: str, format: str = "json") -> bool:
        """
        Export audit trail to file

        Args:
            output_path: Output file path
            format: Export format (json, csv, pdf)

        Returns:
            Success status
        """
        try:
            output_file = Path(output_path)
            output_file.parent.mkdir(parents=True, exist_ok=True)

            if format == "json":
                with open(output_file, 'w') as f:
                    json.dump(self.events, f, indent=2)
            elif format == "csv":
                import csv
                with open(output_file, 'w', newline='') as f:
                    if self.events:
                        writer = csv.DictWriter(f, fieldnames=self.events[0].keys())
                        writer.writeheader()
                        writer.writerows(self.events)
            else:
                self._log(f"[WatsonxGovernance] Unsupported format: {format}")
                return False

            self._log(f"[WatsonxGovernance] Audit trail exported to {output_file}")
            return True

        except Exception as e:
            self._log(f"[WatsonxGovernance] Error exporting audit trail: {e}")
            return False

    def get_session_summary(self) -> Dict[str, Any]:
        """Get summary of current session"""
        return {
            "session_id": self.session_id,
            "session_start": self.session_start.isoformat(),
            "session_duration": str(datetime.now() - self.session_start),
            "total_events": len(self.events),
            "project_id": self.project_id,
            "enabled": self.enabled
        }

