"""
Tests for the migration workflow
"""

import pytest
import logging
from typing import List, Dict, Any
from migration_state import MigrationState
from workflow import MigrationWorkflow, run_migration_workflow


@pytest.fixture
def sample_tibco_files() -> List[Dict[str, Any]]:
    """Sample TIBCO files for testing"""
    return [
        {
            "name": "CreditAggregation.bwp",
            "type": "process",
            "path": "CreditScoring/CreditAggregation.bwp",
            "size": 15420,
            "content": "<?xml version='1.0' encoding='UTF-8'?><bpws:process>..."
        },
        {
            "name": "CreditRequest.xsd",
            "type": "schema",
            "path": "schemas/CreditRequest.xsd", 
            "size": 2100,
            "content": "<?xml version='1.0' encoding='UTF-8'?><xs:schema>..."
        }
    ]


@pytest.fixture
def project_name() -> str:
    """Sample project name"""
    return "test_migration_project"


class TestMigrationWorkflow:
    """Test cases for migration workflow"""
    
    def test_workflow_creation(self):
        """Test workflow can be created"""
        workflow = MigrationWorkflow()
        assert workflow is not None
        assert workflow.workflow is not None
    
    def test_complete_workflow_execution(self, sample_tibco_files, project_name):
        """Test complete workflow execution"""
        # Run the workflow
        result = run_migration_workflow(sample_tibco_files, project_name)
        
        # Verify result structure
        assert isinstance(result, dict)
        assert "project_name" in result
        assert "current_step" in result
        assert "errors" in result
        assert "warnings" in result
        
        # Verify project name is preserved
        assert result["project_name"] == project_name
        
        # Verify workflow progressed through steps
        assert result["current_step"] == "validation"
        
        # Verify no critical errors occurred
        assert len(result["errors"]) == 0, f"Unexpected errors: {result['errors']}"
    
    def test_project_analyzer_step(self, sample_tibco_files, project_name):
        """Test project analyzer produces expected output"""
        workflow = MigrationWorkflow()
        
        initial_state = MigrationState(
            tibco_files=sample_tibco_files,
            project_name=project_name,
            component_inventory={},
            complexity_assessment={},
            bpel_mapping={},
            integration_analysis={},
            target_architecture={},
            migration_strategy={},
            technology_stack={},
            project_structure={},
            data_models=[],
            controllers=[],
            camel_routes=[],
            services=[],
            configurations=[],
            test_suites=[],
            validation_results={},
            current_step="",
            errors=[],
            warnings=[]
        )
        
        # Just test the analyzer step
        from agents.project_analyzer import project_analyzer_agent
        result = project_analyzer_agent(initial_state)
        
        # Verify component inventory was created
        assert "component_inventory" in result
        inventory = result["component_inventory"]
        
        assert "modules" in inventory
        assert "processes" in inventory
        assert "schemas" in inventory
        assert "integrations" in inventory
        assert "configurations" in inventory
        
        # Verify at least some data was analyzed
        assert len(inventory["processes"]) > 0
        assert len(inventory["schemas"]) > 0
    
    def test_complexity_assessment_step(self, sample_tibco_files, project_name):
        """Test complexity assessment produces expected output"""
        from agents.project_analyzer import project_analyzer_agent
        from agents.complexity_assessor import complexity_assessor_agent
        
        # Setup initial state with component inventory
        initial_state = MigrationState(
            tibco_files=sample_tibco_files,
            project_name=project_name,
            component_inventory={},
            complexity_assessment={},
            bpel_mapping={},
            integration_analysis={},
            target_architecture={},
            migration_strategy={},
            technology_stack={},
            project_structure={},
            data_models=[],
            controllers=[],
            camel_routes=[],
            services=[],
            configurations=[],
            test_suites=[],
            validation_results={},
            current_step="",
            errors=[],
            warnings=[]
        )
        
        # Run project analyzer first
        state_after_analysis = project_analyzer_agent(initial_state)
        
        # Run complexity assessor
        result = complexity_assessor_agent(state_after_analysis)
        
        # Verify complexity assessment was created
        assert "complexity_assessment" in result
        assessment = result["complexity_assessment"]
        
        assert "process_assessments" in assessment
        assert "overall_assessment" in assessment
        
        overall = assessment["overall_assessment"]
        assert "total_processes" in overall
        assert "recommended_stack" in overall
        assert "temporal_required" in overall
        assert "estimated_effort_weeks" in overall
    
    def test_bpel_mapping_step(self, sample_tibco_files, project_name):
        """Test BPEL mapping produces expected output"""
        from agents.project_analyzer import project_analyzer_agent
        from agents.complexity_assessor import complexity_assessor_agent
        from agents.bpel_mapper import bpel_mapper_agent
        
        # Setup and run prerequisite steps
        initial_state = MigrationState(
            tibco_files=sample_tibco_files,
            project_name=project_name,
            component_inventory={},
            complexity_assessment={},
            bpel_mapping={},
            integration_analysis={},
            target_architecture={},
            migration_strategy={},
            technology_stack={},
            project_structure={},
            data_models=[],
            controllers=[],
            camel_routes=[],
            services=[],
            configurations=[],
            test_suites=[],
            validation_results={},
            current_step="",
            errors=[],
            warnings=[]
        )
        
        state = project_analyzer_agent(initial_state)
        state = complexity_assessor_agent(state)
        result = bpel_mapper_agent(state)
        
        # Verify BPEL mapping was created
        assert "bpel_mapping" in result
        mapping = result["bpel_mapping"]
        
        assert "process_mappings" in mapping
        assert "global_patterns" in mapping
        
        global_patterns = mapping["global_patterns"]
        assert "identified_eips" in global_patterns
        assert "camel_components_needed" in global_patterns
        assert "spring_boot_features" in global_patterns
    
    def test_temporal_identification_step(self, sample_tibco_files, project_name):
        """Test Temporal identification produces expected output"""
        # Run full workflow to get to temporal identification
        result = run_migration_workflow(sample_tibco_files, project_name)
        
        # Verify temporal analysis was performed
        assert "temporal_candidates" in result
        temporal = result["temporal_candidates"]
        
        assert "temporal_candidates" in temporal
        assert "non_temporal_processes" in temporal
        
        # For our sample data, we expect no temporal candidates
        # (credit aggregation is pure integration)
        assert len(temporal["temporal_candidates"]) == 0
        assert len(temporal["non_temporal_processes"]) > 0
    
    def test_error_handling(self, project_name):
        """Test workflow handles errors gracefully"""
        # Test with invalid TIBCO files
        invalid_files = [
            {
                "name": "invalid.bwp",
                "type": "unknown", 
                "invalid_field": "this should cause issues"
            }
        ]
        
        result = run_migration_workflow(invalid_files, project_name)
        
        # Workflow should complete even with invalid input
        assert isinstance(result, dict)
        assert "project_name" in result
        assert result["project_name"] == project_name
        
        # May have warnings but should not crash
        assert "errors" in result
        assert "warnings" in result
    
    def test_empty_input_handling(self, project_name):
        """Test workflow handles empty input"""
        result = run_migration_workflow([], project_name)
        
        # Should complete without crashing
        assert isinstance(result, dict)
        assert result["project_name"] == project_name
        
        # Should reach final step
        assert result["current_step"] == "validation"


if __name__ == "__main__":
    # Configure logging for tests
    logging.basicConfig(level=logging.INFO)
    
    # Run tests
    pytest.main([__file__, "-v"])