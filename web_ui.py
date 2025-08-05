"""
Web UI for TIBCO BW Migration Tool
Provides real-time migration progress monitoring and interactive controls
"""

import asyncio
import json
import logging
import uuid
from pathlib import Path
from typing import Dict, Any, List, Optional
from datetime import datetime

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, BackgroundTasks
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from config import CONFIG
from input_loader import load_tibco_project
from interactive_workflow import InteractiveWorkflowManager
from migration_state import MigrationState

logger = logging.getLogger(__name__)

# Pydantic models for API
class MigrationRequest(BaseModel):
    source: str
    project_name: Optional[str] = None
    output_directory: Optional[str] = None

class AgentConsentRequest(BaseModel):
    session_id: str
    agent_name: str
    approved: bool

class MigrationSession:
    def __init__(self, session_id: str, source: str, project_name: str):
        self.session_id = session_id
        self.source = source
        self.project_name = project_name
        self.status = "initialized"
        self.current_agent = None
        self.current_step = 0
        self.total_steps = 15
        self.start_time = datetime.now()
        self.end_time = None
        self.state = {}
        self.errors = []
        self.warnings = []
        self.pending_consent = None
        self.websocket_connections = set()

# Global session storage
migration_sessions: Dict[str, MigrationSession] = {}

# FastAPI app
app = FastAPI(
    title="TIBCO BW Migration Tool",
    description="Interactive web interface for TIBCO BusinessWorks to Spring Boot migration",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, List[WebSocket]] = {}

    async def connect(self, websocket: WebSocket, session_id: str):
        await websocket.accept()
        if session_id not in self.active_connections:
            self.active_connections[session_id] = []
        self.active_connections[session_id].append(websocket)

    def disconnect(self, websocket: WebSocket, session_id: str):
        if session_id in self.active_connections:
            self.active_connections[session_id].remove(websocket)

    async def send_personal_message(self, message: dict, session_id: str):
        if session_id in self.active_connections:
            for connection in self.active_connections[session_id]:
                try:
                    await connection.send_text(json.dumps(message))
                except Exception as e:
                    logger.error(f"Error sending WebSocket message: {e}")

    async def broadcast_to_session(self, message: dict, session_id: str):
        await self.send_personal_message(message, session_id)

manager = ConnectionManager()

# Static files for web UI
static_dir = Path(__file__).parent / "static"
static_dir.mkdir(exist_ok=True)

app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

@app.get("/", response_class=HTMLResponse)
async def get_index():
    """Serve the main web UI"""
    return HTMLResponse(content=get_html_content())

@app.post("/api/migration/start")
async def start_migration(request: MigrationRequest, background_tasks: BackgroundTasks):
    """Start a new migration session"""
    try:
        # Generate session ID
        session_id = str(uuid.uuid4())
        
        # Load TIBCO project
        logger.info(f"Loading TIBCO project from: {request.source}")
        tibco_files = load_tibco_project(request.source)
        
        # Extract project name if not provided
        if not request.project_name:
            project_name = extract_project_name_from_source(request.source)
        else:
            project_name = request.project_name
        
        # Create migration session
        session = MigrationSession(session_id, request.source, project_name)
        migration_sessions[session_id] = session
        
        # Start migration in background
        background_tasks.add_task(run_migration_background, session_id, tibco_files, project_name)
        
        return {
            "session_id": session_id,
            "project_name": project_name,
            "files_loaded": len(tibco_files),
            "status": "started"
        }
        
    except Exception as e:
        logger.error(f"Failed to start migration: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/migration/{session_id}/status")
async def get_migration_status(session_id: str):
    """Get current migration status"""
    if session_id not in migration_sessions:
        raise HTTPException(status_code=404, detail="Migration session not found")
    
    session = migration_sessions[session_id]
    
    return {
        "session_id": session_id,
        "status": session.status,
        "current_agent": session.current_agent,
        "current_step": session.current_step,
        "total_steps": session.total_steps,
        "progress_percentage": (session.current_step / session.total_steps) * 100,
        "project_name": session.project_name,
        "start_time": session.start_time.isoformat(),
        "end_time": session.end_time.isoformat() if session.end_time else None,
        "errors": session.errors,
        "warnings": session.warnings,
        "pending_consent": session.pending_consent
    }

@app.post("/api/migration/{session_id}/consent")
async def submit_agent_consent(session_id: str, request: AgentConsentRequest):
    """Submit consent for agent execution"""
    if session_id not in migration_sessions:
        raise HTTPException(status_code=404, detail="Migration session not found")
    
    session = migration_sessions[session_id]
    
    if session.pending_consent != request.agent_name:
        raise HTTPException(status_code=400, detail="No pending consent for this agent")
    
    # Send consent decision via WebSocket
    await manager.broadcast_to_session({
        "type": "consent_decision",
        "agent_name": request.agent_name,
        "approved": request.approved
    }, session_id)
    
    session.pending_consent = None
    
    return {"status": "consent_submitted"}

@app.get("/api/migration/{session_id}/results")
async def get_migration_results(session_id: str):
    """Get migration results"""
    if session_id not in migration_sessions:
        raise HTTPException(status_code=404, detail="Migration session not found")
    
    session = migration_sessions[session_id]
    
    if session.status != "completed":
        raise HTTPException(status_code=400, detail="Migration not completed yet")
    
    return {
        "session_id": session_id,
        "project_name": session.project_name,
        "status": session.status,
        "state": session.state,
        "duration": (session.end_time - session.start_time).total_seconds() if session.end_time else None,
        "errors": session.errors,
        "warnings": session.warnings
    }

@app.websocket("/ws/{session_id}")
async def websocket_endpoint(websocket: WebSocket, session_id: str):
    """WebSocket endpoint for real-time updates"""
    await manager.connect(websocket, session_id)
    
    try:
        while True:
            # Keep connection alive and listen for client messages
            data = await websocket.receive_text()
            message = json.loads(data)
            
            # Handle different message types
            if message.get("type") == "ping":
                await websocket.send_text(json.dumps({"type": "pong"}))
                
    except WebSocketDisconnect:
        manager.disconnect(websocket, session_id)

async def run_migration_background(session_id: str, tibco_files: List[Dict[str, Any]], project_name: str):
    """Run migration in background with WebSocket updates"""
    session = migration_sessions[session_id]
    
    try:
        session.status = "running"
        
        # Create custom interactive workflow manager for web UI
        workflow_manager = WebUIWorkflowManager(CONFIG, session_id, manager)
        
        # Run migration
        final_state = await workflow_manager.run_web_migration(tibco_files, project_name)
        
        # Update session
        session.state = final_state
        session.status = "completed"
        session.end_time = datetime.now()
        
        # Send completion notification
        await manager.broadcast_to_session({
            "type": "migration_completed",
            "status": "success",
            "results": make_json_safe(final_state)
        }, session_id)
        
    except Exception as e:
        logger.error(f"Migration failed for session {session_id}: {e}")
        session.status = "failed"
        session.errors.append(str(e))
        session.end_time = datetime.now()
        
        await manager.broadcast_to_session({
            "type": "migration_failed",
            "error": str(e)
        }, session_id)

class WebUIWorkflowManager:
    """Custom workflow manager for web UI integration"""
    
    def __init__(self, config, session_id: str, connection_manager: ConnectionManager):
        self.config = config
        self.session_id = session_id
        self.manager = connection_manager
        self.workflow_manager = InteractiveWorkflowManager(config)
    
    async def run_web_migration(self, tibco_files: List[Dict[str, Any]], project_name: str) -> Dict[str, Any]:
        """Run migration with web UI updates"""
        
        # Initialize state
        state = MigrationState({
            "project_name": project_name,
            "tibco_files": tibco_files,
            "current_step": "initialization",
            "errors": [],
            "warnings": []
        })
        
        session = migration_sessions[self.session_id]
        
        # Process each agent
        for i, agent_info in enumerate(self.workflow_manager.agents):
            try:
                session.current_step = i + 1
                session.current_agent = agent_info["name"]
                
                # Send agent start notification
                await self.manager.broadcast_to_session({
                    "type": "agent_started",
                    "agent": make_agent_info_json_safe(agent_info),
                    "step": i + 1,
                    "total_steps": len(self.workflow_manager.agents)
                }, self.session_id)
                
                # Request user consent
                session.pending_consent = agent_info["name"]
                
                await self.manager.broadcast_to_session({
                    "type": "consent_requested",
                    "agent": make_agent_info_json_safe(agent_info),
                    "description": agent_info["description"]
                }, self.session_id)
                
                # Wait for consent (simplified for web UI - auto-approve after timeout)
                await asyncio.sleep(2)  # Give user time to respond
                
                if session.pending_consent == agent_info["name"]:
                    # Auto-approve if no response
                    session.pending_consent = None
                
                # Execute agent
                await self.manager.broadcast_to_session({
                    "type": "agent_executing",
                    "agent": agent_info["name"]
                }, self.session_id)
                
                # Import and execute the actual agent
                state = await self._execute_agent_async(agent_info, state)
                
                # Send completion notification
                await self.manager.broadcast_to_session({
                    "type": "agent_completed",
                    "agent": agent_info["name"],
                    "results": self._extract_agent_results(agent_info["name"], state)
                }, self.session_id)
                
            except Exception as e:
                logger.error(f"Agent {agent_info['name']} failed: {e}")
                session.errors.append(f"Agent {agent_info['name']} failed: {str(e)}")
                
                await self.manager.broadcast_to_session({
                    "type": "agent_failed",
                    "agent": agent_info["name"],
                    "error": str(e)
                }, self.session_id)
        
        return state
    
    async def _execute_agent_async(self, agent_info: Dict[str, Any], state: MigrationState) -> MigrationState:
        """Execute agent asynchronously"""
        # This is a simplified version - in a real implementation,
        # you'd want to run the actual agent functions asynchronously
        
        # Import the agent function dynamically
        agent_name = agent_info["name"]
        
        if agent_name == "project_analyzer":
            from agents.project_analyzer import project_analyzer_agent
            agent_func = project_analyzer_agent
        elif agent_name == "complexity_assessor":
            from agents.complexity_assessor import complexity_assessor_agent
            agent_func = complexity_assessor_agent
        # ... (add all other agents)
        else:
            # Mock execution for unknown agents
            return state
        
        # Execute in thread pool to avoid blocking
        import concurrent.futures
        
        loop = asyncio.get_event_loop()
        with concurrent.futures.ThreadPoolExecutor() as executor:
            result = await loop.run_in_executor(executor, agent_func, state)
        
        return result
    
    def _extract_agent_results(self, agent_name: str, state: MigrationState) -> Dict[str, Any]:
        """Extract relevant results for agent"""
        results = {}
        
        if agent_name == "project_analyzer":
            inventory = state.get("component_inventory", {})
            results = {
                "modules": len(inventory.get("modules", [])),
                "processes": len(inventory.get("processes", [])),
                "schemas": len(inventory.get("schemas", []))
            }
        elif agent_name == "complexity_assessor":
            assessment = state.get("complexity_assessment", {})
            overall = assessment.get("overall_assessment", {})
            results = {
                "complexity_score": overall.get("total_complexity_score", 0),
                "effort": overall.get("estimated_effort", "Unknown")
            }
        # Add more result extraction logic for other agents
        
        return results

def extract_project_name_from_source(source: str) -> str:
    """Extract project name from source path or URL"""
    if source.startswith('http'):
        # Extract from GitHub URL
        import re
        match = re.search(r'/([^/]+?)(?:\.git)?/?$', source)
        if match:
            return match.group(1).replace('-', '_').lower()
    else:
        # Use directory name
        return Path(source).name.replace('-', '_').lower()
    
    return "migrated_project"

def get_html_content() -> str:
    """Generate the main HTML page"""
    return """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>TIBCO BW Migration Tool</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            color: #333;
        }
        
        .container {
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
        }
        
        .header {
            text-align: center;
            margin-bottom: 30px;
            color: white;
        }
        
        .header h1 {
            font-size: 2.5em;
            margin-bottom: 10px;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
        }
        
        .header p {
            font-size: 1.2em;
            opacity: 0.9;
        }
        
        .main-content {
            background: white;
            border-radius: 15px;
            padding: 30px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
        }
        
        .form-section {
            margin-bottom: 30px;
        }
        
        .form-group {
            margin-bottom: 20px;
        }
        
        .form-group label {
            display: block;
            margin-bottom: 5px;
            font-weight: 600;
            color: #555;
        }
        
        .form-group input {
            width: 100%;
            padding: 12px;
            border: 2px solid #ddd;
            border-radius: 8px;
            font-size: 16px;
            transition: border-color 0.3s;
        }
        
        .form-group input:focus {
            outline: none;
            border-color: #667eea;
        }
        
        .btn {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 12px 30px;
            border: none;
            border-radius: 8px;
            font-size: 16px;
            cursor: pointer;
            transition: transform 0.2s;
        }
        
        .btn:hover {
            transform: translateY(-2px);
        }
        
        .btn:disabled {
            opacity: 0.6;
            cursor: not-allowed;
            transform: none;
        }
        
        .migration-status {
            display: none;
            margin-top: 30px;
        }
        
        .progress-container {
            background: #f5f5f5;
            border-radius: 10px;
            padding: 20px;
            margin-bottom: 20px;
        }
        
        .progress-bar {
            width: 100%;
            height: 20px;
            background: #ddd;
            border-radius: 10px;
            overflow: hidden;
            margin-bottom: 10px;
        }
        
        .progress-fill {
            height: 100%;
            background: linear-gradient(90deg, #667eea, #764ba2);
            width: 0%;
            transition: width 0.3s;
        }
        
        .agent-info {
            background: white;
            border: 2px solid #e0e0e0;
            border-radius: 10px;
            padding: 20px;
            margin-bottom: 15px;
        }
        
        .agent-info.active {
            border-color: #667eea;
            box-shadow: 0 5px 15px rgba(102, 126, 234, 0.2);
        }
        
        .agent-info.completed {
            border-color: #4caf50;
            background: #f8fff8;
        }
        
        .agent-title {
            font-size: 1.2em;
            font-weight: 600;
            margin-bottom: 5px;
        }
        
        .agent-description {
            color: #666;
            margin-bottom: 10px;
        }
        
        .agent-status {
            padding: 5px 10px;
            border-radius: 5px;
            font-size: 0.9em;
            font-weight: 600;
        }
        
        .status-pending {
            background: #fff3cd;
            color: #856404;
        }
        
        .status-active {
            background: #cce5ff;
            color: #004085;
        }
        
        .status-completed {
            background: #d4edda;
            color: #155724;
        }
        
        .consent-modal {
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: rgba(0,0,0,0.5);
            display: none;
            align-items: center;
            justify-content: center;
            z-index: 1000;
        }
        
        .consent-content {
            background: white;
            padding: 30px;
            border-radius: 15px;
            max-width: 500px;
            text-align: center;
        }
        
        .consent-buttons {
            margin-top: 20px;
        }
        
        .consent-buttons button {
            margin: 0 10px;
        }
        
        .btn-approve {
            background: #28a745;
        }
        
        .btn-reject {
            background: #dc3545;
        }
        
        .results-section {
            display: none;
            margin-top: 30px;
        }
        
        .results-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-top: 20px;
        }
        
        .result-card {
            background: #f8f9fa;
            padding: 20px;
            border-radius: 10px;
            text-align: center;
        }
        
        .result-card h3 {
            margin-bottom: 10px;
            color: #667eea;
        }
        
        .result-number {
            font-size: 2em;
            font-weight: bold;
            color: #333;
        }
        
        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }
        
        .spinner {
            display: inline-block;
            width: 20px;
            height: 20px;
            border: 3px solid #f3f3f3;
            border-top: 3px solid #667eea;
            border-radius: 50%;
            animation: spin 1s linear infinite;
            margin-right: 10px;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🚀 TIBCO BW Migration Tool</h1>
            <p>Transform your TIBCO BusinessWorks applications to modern Spring Boot microservices</p>
        </div>
        
        <div class="main-content">
            <div id="migration-form" class="form-section">
                <h2>Start Migration</h2>
                <div class="form-group">
                    <label for="source">TIBCO Project Source:</label>
                    <input type="text" id="source" placeholder="Enter local directory path or GitHub URL..." />
                </div>
                <div class="form-group">
                    <label for="project-name">Project Name (optional):</label>
                    <input type="text" id="project-name" placeholder="Auto-detected if not specified" />
                </div>
                <button id="start-migration" class="btn">Start Migration</button>
            </div>
            
            <div id="migration-status" class="migration-status">
                <h2>Migration Progress</h2>
                <div class="progress-container">
                    <div class="progress-bar">
                        <div id="progress-fill" class="progress-fill"></div>
                    </div>
                    <div id="progress-text">Initializing...</div>
                </div>
                
                <div id="agents-list"></div>
            </div>
            
            <div id="results-section" class="results-section">
                <h2>Migration Results</h2>
                <div class="results-grid" id="results-grid">
                    <!-- Results will be populated here -->
                </div>
            </div>
        </div>
    </div>
    
    <!-- Consent Modal -->
    <div id="consent-modal" class="consent-modal">
        <div class="consent-content">
            <h3 id="consent-title">Agent Execution Consent</h3>
            <p id="consent-description">Description will appear here</p>
            <div class="consent-buttons">
                <button id="consent-approve" class="btn btn-approve">Approve</button>
                <button id="consent-reject" class="btn btn-reject">Reject</button>
            </div>
        </div>
    </div>
    
    <script>
        let currentSession = null;
        let websocket = null;
        let currentConsent = null;
        
        // DOM elements
        const startButton = document.getElementById('start-migration');
        const sourceInput = document.getElementById('source');
        const projectNameInput = document.getElementById('project-name');
        const migrationStatus = document.getElementById('migration-status');
        const migrationForm = document.getElementById('migration-form');
        const progressFill = document.getElementById('progress-fill');
        const progressText = document.getElementById('progress-text');
        const agentsList = document.getElementById('agents-list');
        const consentModal = document.getElementById('consent-modal');
        const consentTitle = document.getElementById('consent-title');
        const consentDescription = document.getElementById('consent-description');
        const resultsSection = document.getElementById('results-section');
        const resultsGrid = document.getElementById('results-grid');
        
        // Event listeners
        startButton.addEventListener('click', startMigration);
        document.getElementById('consent-approve').addEventListener('click', () => submitConsent(true));
        document.getElementById('consent-reject').addEventListener('click', () => submitConsent(false));
        
        async function startMigration() {
            const source = sourceInput.value.trim();
            if (!source) {
                alert('Please enter a source path or URL');
                return;
            }
            
            startButton.disabled = true;
            startButton.innerHTML = '<div class="spinner"></div>Starting...';
            
            try {
                const response = await fetch('/api/migration/start', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({
                        source: source,
                        project_name: projectNameInput.value.trim() || null
                    })
                });
                
                if (!response.ok) {
                    throw new Error(`HTTP error! status: ${response.status}`);
                }
                
                const data = await response.json();
                currentSession = data.session_id;
                
                // Hide form and show status
                migrationForm.style.display = 'none';
                migrationStatus.style.display = 'block';
                
                // Connect WebSocket
                connectWebSocket();
                
                // Initialize agents list
                initializeAgentsList();
                
            } catch (error) {
                alert(`Failed to start migration: ${error.message}`);
                startButton.disabled = false;
                startButton.innerHTML = 'Start Migration';
            }
        }
        
        function connectWebSocket() {
            const wsUrl = `ws://${window.location.host}/ws/${currentSession}`;
            websocket = new WebSocket(wsUrl);
            
            websocket.onmessage = function(event) {
                const message = JSON.parse(event.data);
                handleWebSocketMessage(message);
            };
            
            websocket.onclose = function() {
                console.log('WebSocket connection closed');
            };
            
            websocket.onerror = function(error) {
                console.error('WebSocket error:', error);
            };
        }
        
        function handleWebSocketMessage(message) {
            switch (message.type) {
                case 'agent_started':
                    updateAgentStatus(message.agent.name, 'active');
                    updateProgress(message.step, message.total_steps, `Executing ${message.agent.title}...`);
                    break;
                    
                case 'consent_requested':
                    showConsentModal(message.agent);
                    break;
                    
                case 'agent_executing':
                    updateAgentStatus(message.agent, 'executing');
                    break;
                    
                case 'agent_completed':
                    updateAgentStatus(message.agent, 'completed');
                    break;
                    
                case 'agent_failed':
                    updateAgentStatus(message.agent, 'failed');
                    break;
                    
                case 'migration_completed':
                    showResults(message.results);
                    break;
                    
                case 'migration_failed':
                    alert(`Migration failed: ${message.error}`);
                    break;
            }
        }
        
        function initializeAgentsList() {
            const agents = [
                {name: 'project_analyzer', title: '📁 Project Analyzer', description: 'Analyzes TIBCO project structure'},
                {name: 'complexity_assessor', title: '📊 Complexity Assessor', description: 'Evaluates migration complexity'},
                {name: 'bpel_mapper', title: '🔄 BPEL Mapper', description: 'Maps BPEL patterns to Camel EIPs'},
                {name: 'temporal_identifier', title: '⏰ Temporal Identifier', description: 'Identifies Temporal workflow candidates'},
                {name: 'architecture_designer', title: '🏗️ Architecture Designer', description: 'Designs Spring Boot architecture'},
                {name: 'project_scaffolder', title: '🚧 Project Scaffolder', description: 'Generates project structure'},
                {name: 'data_model_generator', title: '💾 Data Model Generator', description: 'Converts XSD to Java models'},
                {name: 'controller_generator', title: '🎮 Controller Generator', description: 'Generates REST controllers'},
                {name: 'camel_route_generator', title: '🐪 Camel Route Generator', description: 'Creates Camel routes'},
                {name: 'service_generator', title: '⚙️ Service Generator', description: 'Creates service layer'},
                {name: 'processor_generator', title: '🔧 Processor Generator', description: 'Generates Camel processors'},
                {name: 'config_generator', title: '⚙️ Configuration Generator', description: 'Creates configuration files'},
                {name: 'test_generator', title: '🧪 Test Generator', description: 'Generates test suites'},
                {name: 'validation_agent', title: '✅ Validation Agent', description: 'Validates generated code'},
                {name: 'debugging_agent', title: '🐛 Debugging Agent', description: 'Fixes compilation errors'}
            ];
            
            agentsList.innerHTML = agents.map(agent => `
                <div id="agent-${agent.name}" class="agent-info">
                    <div class="agent-title">${agent.title}</div>
                    <div class="agent-description">${agent.description}</div>
                    <div class="agent-status status-pending">Pending</div>
                </div>
            `).join('');
        }
        
        function updateAgentStatus(agentName, status) {
            const agentElement = document.getElementById(`agent-${agentName}`);
            if (agentElement) {
                const statusElement = agentElement.querySelector('.agent-status');
                
                // Remove old classes
                agentElement.classList.remove('active', 'completed');
                statusElement.classList.remove('status-pending', 'status-active', 'status-completed');
                
                // Add new classes
                if (status === 'active' || status === 'executing') {
                    agentElement.classList.add('active');
                    statusElement.classList.add('status-active');
                    statusElement.textContent = status === 'executing' ? 'Executing...' : 'Active';
                } else if (status === 'completed') {
                    agentElement.classList.add('completed');
                    statusElement.classList.add('status-completed');
                    statusElement.textContent = 'Completed';
                } else if (status === 'failed') {
                    statusElement.classList.add('status-pending');
                    statusElement.textContent = 'Failed';
                    statusElement.style.background = '#f8d7da';
                    statusElement.style.color = '#721c24';
                }
            }
        }
        
        function updateProgress(current, total, text) {
            const percentage = (current / total) * 100;
            progressFill.style.width = `${percentage}%`;
            progressText.textContent = text;
        }
        
        function showConsentModal(agent) {
            currentConsent = agent;
            consentTitle.textContent = `Execute ${agent.title}?`;
            consentDescription.textContent = agent.description;
            consentModal.style.display = 'flex';
        }
        
        async function submitConsent(approved) {
            if (!currentConsent) return;
            
            try {
                await fetch(`/api/migration/${currentSession}/consent`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({
                        session_id: currentSession,
                        agent_name: currentConsent.name,
                        approved: approved
                    })
                });
                
                consentModal.style.display = 'none';
                currentConsent = null;
                
            } catch (error) {
                console.error('Failed to submit consent:', error);
            }
        }
        
        function showResults(results) {
            // Hide migration status and show results
            migrationStatus.style.display = 'none';
            resultsSection.style.display = 'block';
            
            // Extract key metrics
            const metrics = [
                { title: 'Data Models', value: results.data_models?.length || 0 },
                { title: 'Controllers', value: results.controllers?.length || 0 },
                { title: 'Camel Routes', value: results.camel_routes?.length || 0 },
                { title: 'Services', value: results.services?.length || 0 },
                { title: 'Test Classes', value: results.test_suites?.length || 0 },
                { title: 'Configuration Files', value: results.configurations?.length || 0 }
            ];
            
            resultsGrid.innerHTML = metrics.map(metric => `
                <div class="result-card">
                    <h3>${metric.title}</h3>
                    <div class="result-number">${metric.value}</div>
                </div>
            `).join('');
        }
    </script>
</body>
</html>
    """

def make_agent_info_json_safe(agent_info):
    """Return a copy of agent_info with only JSON-serializable fields."""
    safe = {}
    for k, v in agent_info.items():
        if isinstance(v, (str, int, float, bool, list, dict, type(None))):
            safe[k] = v
    return safe

def make_json_safe(obj):
    if isinstance(obj, dict):
        return {k: make_json_safe(v) for k, v in obj.items() if not callable(v)}
    elif isinstance(obj, list):
        return [make_json_safe(i) for i in obj]
    elif isinstance(obj, (str, int, float, bool, type(None))):
        return obj
    elif hasattr(obj, '__dict__'):
        return make_json_safe(vars(obj))
    else:
        return str(obj)

if __name__ == "__main__":
    import uvicorn
    
    # Configure logging
    logging.basicConfig(level=logging.INFO)
    
    # Start the web server
    uvicorn.run(
        app,
        host=CONFIG.web_ui_host,
        port=CONFIG.web_ui_port,
        log_level="info"
    )