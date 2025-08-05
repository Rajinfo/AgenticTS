"""
Input Loader for TIBCO BW Migration Tool
Supports loading from local directories and GitHub repositories
"""

import os
import shutil
import tempfile
import logging
import subprocess
from typing import List, Dict, Any, Optional
from pathlib import Path
import json
import xml.etree.ElementTree as ET

logger = logging.getLogger(__name__)


class TibcoProjectLoader:
    """Loads TIBCO BW projects from various sources"""
    
    def __init__(self):
        self.supported_extensions = {
            '.bwp': 'process',
            '.bwm': 'module',
            '.xsd': 'schema',
            '.wsdl': 'service_descriptor',
            '.json': 'service_descriptor',
            '.httpClientResource': 'resource',
            '.httpConnResource': 'resource',
            '.substvar': 'variable',
            '.properties': 'configuration'
        }
    
    def load_project(self, source: str) -> Dict[str, Any]:
        """
        Load TIBCO project from source (local path or GitHub URL)
        
        Args:
            source: Local directory path or GitHub URL
            
        Returns:
            Dict containing project metadata and files
        """
        logger.info(f"Loading TIBCO project from: {source}")
        
        if self._is_github_url(source):
            return self._load_from_github(source)
        elif os.path.isdir(source):
            return self._load_from_local_directory(source)
        else:
            raise ValueError(f"Invalid source: {source}. Must be a local directory or GitHub URL.")
    
    def _is_github_url(self, source: str) -> bool:
        """Check if source is a GitHub URL"""
        return source.startswith(('https://github.com/', 'git@github.com:', 'github.com/'))
    
    def _load_from_github(self, github_url: str) -> Dict[str, Any]:
        """Clone GitHub repository and load project"""
        logger.info(f"Cloning GitHub repository: {github_url}")
        
        with tempfile.TemporaryDirectory() as temp_dir:
            try:
                # Clone the repository
                self._clone_repository(github_url, temp_dir)
                
                # Find TIBCO project in cloned repo
                tibco_project_path = self._find_tibco_project_root(temp_dir)
                if not tibco_project_path:
                    raise ValueError("No TIBCO BW project found in the repository")
                
                # Load project from cloned directory
                return self._load_from_local_directory(tibco_project_path)
                
            except Exception as e:
                logger.error(f"Failed to load from GitHub: {str(e)}")
                raise
    
    def _clone_repository(self, github_url: str, target_dir: str):
        """Clone GitHub repository using git"""
        try:
            # Normalize GitHub URL
            if not github_url.startswith('https://'):
                if github_url.startswith('github.com/'):
                    github_url = f"https://{github_url}"
                elif github_url.startswith('git@github.com:'):
                    # Convert SSH to HTTPS
                    github_url = github_url.replace('git@github.com:', 'https://github.com/')
            
            # Ensure .git suffix
            if not github_url.endswith('.git'):
                github_url += '.git'
            
            # Clone repository
            result = subprocess.run(
                ['git', 'clone', github_url, target_dir],
                capture_output=True,
                text=True,
                timeout=300  # 5 minute timeout
            )
            
            if result.returncode != 0:
                raise RuntimeError(f"Git clone failed: {result.stderr}")
                
            logger.info("Repository cloned successfully")
            
        except subprocess.TimeoutExpired:
            raise RuntimeError("Git clone operation timed out")
        except FileNotFoundError:
            raise RuntimeError("Git command not found. Please ensure Git is installed.")
        except Exception as e:
            raise RuntimeError(f"Failed to clone repository: {str(e)}")
    
    def _find_tibco_project_root(self, directory: str) -> Optional[str]:
        """Find the root directory of TIBCO BW project"""
        logger.info("Searching for TIBCO BW project structure...")
        
        # Look for common TIBCO BW indicators
        tibco_indicators = [
            'META-INF/TIBCO.xml',
            'META-INF/module.bwm',
            'META-INF/MANIFEST.MF',
            'Processes',
            'Schemas',
            'Service Descriptors',
            'Resources'
        ]
        
        # Search recursively for TIBCO project structure
        for root, dirs, files in os.walk(directory):
            found_indicators = 0
            
            # Check for TIBCO indicators in current directory
            for indicator in tibco_indicators:
                indicator_path = os.path.join(root, indicator)
                if os.path.exists(indicator_path):
                    found_indicators += 1
            
            # If we found multiple indicators, this is likely the project root
            if found_indicators >= 2:
                logger.info(f"Found TIBCO BW project at: {root}")
                return root
        
        # If no clear project root found, return the directory with most .bwp files
        best_candidate = None
        max_bwp_files = 0
        
        for root, dirs, files in os.walk(directory):
            bwp_count = len([f for f in files if f.endswith('.bwp')])
            if bwp_count > max_bwp_files:
                max_bwp_files = bwp_count
                best_candidate = root
        
        if best_candidate and max_bwp_files > 0:
            logger.info(f"Using directory with most BW processes: {best_candidate}")
            return best_candidate
        
        logger.warning("No clear TIBCO BW project structure found")
        return directory
    
    def _load_from_local_directory(self, directory: str) -> Dict[str, Any]:
        """Load TIBCO project from local directory"""
        logger.info(f"Loading project from local directory: {directory}")
        
        if not os.path.isdir(directory):
            raise ValueError(f"Directory does not exist: {directory}")
        
        project_data = {
            "source_type": "local",
            "source_path": directory,
            "project_name": self._extract_project_name(directory),
            "files": [],
            "modules": [],
            "processes": [],
            "schemas": [],
            "service_descriptors": [],
            "resources": [],
            "configurations": []
        }
        
        # Scan directory recursively for TIBCO files
        for root, dirs, files in os.walk(directory):
            for file in files:
                file_path = os.path.join(root, file)
                relative_path = os.path.relpath(file_path, directory)
                
                # Skip certain directories/files
                if self._should_skip_file(relative_path):
                    continue
                
                file_info = self._analyze_file(file_path, relative_path)
                if file_info:
                    project_data["files"].append(file_info)
                    
                    # Categorize files
                    file_type = file_info["type"]
                    if file_type == "process":
                        project_data["processes"].append(file_info)
                    elif file_type == "module":
                        project_data["modules"].append(file_info)
                    elif file_type == "schema":
                        project_data["schemas"].append(file_info)
                    elif file_type == "service_descriptor":
                        project_data["service_descriptors"].append(file_info)
                    elif file_type == "resource":
                        project_data["resources"].append(file_info)
                    elif file_type == "configuration":
                        project_data["configurations"].append(file_info)
        
        logger.info(f"Loaded project with {len(project_data['files'])} files")
        logger.info(f"  - {len(project_data['processes'])} processes")
        logger.info(f"  - {len(project_data['modules'])} modules")
        logger.info(f"  - {len(project_data['schemas'])} schemas")
        logger.info(f"  - {len(project_data['service_descriptors'])} service descriptors")
        
        return project_data
    
    def _extract_project_name(self, directory: str) -> str:
        """Extract project name from directory or TIBCO metadata"""
        
        # Try to get name from TIBCO.xml
        tibco_xml_path = os.path.join(directory, "META-INF", "TIBCO.xml")
        if os.path.exists(tibco_xml_path):
            try:
                tree = ET.parse(tibco_xml_path)
                root = tree.getroot()
                name_elem = root.find(".//name")
                if name_elem is not None and name_elem.text:
                    return name_elem.text
            except Exception as e:
                logger.warning(f"Could not parse TIBCO.xml: {e}")
        
        # Try to get name from MANIFEST.MF
        manifest_path = os.path.join(directory, "META-INF", "MANIFEST.MF")
        if os.path.exists(manifest_path):
            try:
                with open(manifest_path, 'r') as f:
                    for line in f:
                        if line.startswith('Bundle-Name:') or line.startswith('Bundle-SymbolicName:'):
                            return line.split(':', 1)[1].strip()
            except Exception as e:
                logger.warning(f"Could not parse MANIFEST.MF: {e}")
        
        # Fallback to directory name
        return os.path.basename(directory.rstrip('/\\'))
    
    def _should_skip_file(self, relative_path: str) -> bool:
        """Check if file should be skipped"""
        skip_patterns = [
            '.git/',
            '__pycache__/',
            '.DS_Store',
            'Thumbs.db',
            '*.tmp',
            '*.Zone.Identifier'
        ]
        
        for pattern in skip_patterns:
            if pattern in relative_path or relative_path.endswith(pattern.replace('*', '')):
                return True
        
        return False
    
    def _analyze_file(self, file_path: str, relative_path: str) -> Optional[Dict[str, Any]]:
        """Analyze individual file and extract metadata"""
        try:
            file_ext = Path(file_path).suffix.lower()
            file_type = self.supported_extensions.get(file_ext, "unknown")
            
            if file_type == "unknown":
                return None
            
            # Get file stats
            stat = os.stat(file_path)
            
            file_info = {
                "name": os.path.basename(file_path),
                "type": file_type,
                "path": relative_path,
                "full_path": file_path,
                "size": stat.st_size,
                "extension": file_ext,
                "content": None
            }
            
            # Read content for specific file types
            if file_type in ["process", "module", "schema", "service_descriptor", "configuration"]:
                file_info["content"] = self._read_file_content(file_path, file_type)
                
                # Extract additional metadata based on file type
                if file_type == "process":
                    file_info.update(self._analyze_bwp_process(file_path))
                elif file_type == "schema":
                    file_info.update(self._analyze_xsd_schema(file_path))
                elif file_type == "service_descriptor" and file_ext == ".json":
                    file_info.update(self._analyze_json_service_descriptor(file_path))
            
            return file_info
            
        except Exception as e:
            logger.warning(f"Could not analyze file {file_path}: {e}")
            return None
    
    def _read_file_content(self, file_path: str, file_type: str) -> str:
        """Read file content with appropriate encoding"""
        try:
            # Use UTF-8 for most files, but handle binary gracefully
            with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
                content = f.read()
                
            # Truncate very large files
            if len(content) > 50000:  # 50KB limit
                content = content[:50000] + "\n... (truncated)"
                
            return content
            
        except Exception as e:
            logger.warning(f"Could not read file content {file_path}: {e}")
            return ""
    
    def _analyze_bwp_process(self, file_path: str) -> Dict[str, Any]:
        """Extract metadata from BW process file"""
        metadata = {}
        
        try:
            tree = ET.parse(file_path)
            root = tree.getroot()
            
            # Extract process name and namespace
            metadata["process_name"] = root.get("name", "")
            metadata["target_namespace"] = root.get("targetNamespace", "")
            
            # Count activities
            activities = root.findall(".//*[@name]")
            metadata["activity_count"] = len(activities)
            
            # Find service interfaces
            interfaces = root.findall(".//sca:interface", namespaces={
                'sca': 'http://docs.oasis-open.org/ns/opencsa/sca/200912'
            })
            metadata["interfaces"] = [iface.get("interface", "") for iface in interfaces]
            
        except Exception as e:
            logger.warning(f"Could not analyze BWP process {file_path}: {e}")
        
        return metadata
    
    def _analyze_xsd_schema(self, file_path: str) -> Dict[str, Any]:
        """Extract metadata from XSD schema file"""
        metadata = {}
        
        try:
            tree = ET.parse(file_path)
            root = tree.getroot()
            
            metadata["target_namespace"] = root.get("targetNamespace", "")
            
            # Count elements and types
            elements = root.findall(".//{http://www.w3.org/2001/XMLSchema}element")
            complex_types = root.findall(".//{http://www.w3.org/2001/XMLSchema}complexType")
            
            metadata["element_count"] = len(elements)
            metadata["complex_type_count"] = len(complex_types)
            
            # Extract element names
            metadata["elements"] = [elem.get("name", "") for elem in elements if elem.get("name")]
            
        except Exception as e:
            logger.warning(f"Could not analyze XSD schema {file_path}: {e}")
        
        return metadata
    
    def _analyze_json_service_descriptor(self, file_path: str) -> Dict[str, Any]:
        """Extract metadata from JSON service descriptor"""
        metadata = {}
        
        try:
            with open(file_path, 'r') as f:
                json_data = json.load(f)
            
            if "swagger" in json_data:
                metadata["api_version"] = json_data.get("swagger", "")
                metadata["title"] = json_data.get("info", {}).get("title", "")
                metadata["version"] = json_data.get("info", {}).get("version", "")
                metadata["base_path"] = json_data.get("basePath", "")
                
                # Extract paths
                paths = json_data.get("paths", {})
                metadata["endpoint_count"] = len(paths)
                metadata["endpoints"] = list(paths.keys())
                
        except Exception as e:
            logger.warning(f"Could not analyze JSON service descriptor {file_path}: {e}")
        
        return metadata


def load_tibco_project(source: str) -> List[Dict[str, Any]]:
    """
    Main function to load TIBCO project and convert to migration format
    
    Args:
        source: Local directory path or GitHub URL
        
    Returns:
        List of file dictionaries compatible with migration workflow
    """
    loader = TibcoProjectLoader()
    project_data = loader.load_project(source)
    
    # Convert to format expected by migration workflow
    return project_data["files"]