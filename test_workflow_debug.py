#!/usr/bin/env python3
"""
Debug the workflow execution to see what's happening with the JSON parsing.
"""

import sys
import os
import json

# Add the current directory to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_workflow_execution():
    """Test the workflow execution step by step."""
    print("🔍 Testing Workflow Execution Debug")
    print("=" * 50)
    
    try:
        from agents import InvestmentEvaluationWorkflow
        from crewai import Crew
        
        # Create workflow
        workflow = InvestmentEvaluationWorkflow(discount_rate=0.10)
        print("✅ Workflow created")
        
        # Test project description
        project_description = """
        Solar Panel Installation Project requires an initial investment of $50,000.
        The project will generate the following cash flows:
        - Year 1: $18,000
        - Year 2: $20,000  
        - Year 3: $22,000
        - Year 4: $24,000
        """
        
        print(f"📝 Testing project: {project_description.strip()}")
        
        # Create tasks manually
        extraction_task, evaluation_task, decision_task = workflow.create_workflow_tasks(project_description)
        print("✅ Tasks created")
        
        # Create crew manually
        workflow_crew = Crew(
            agents=[
                workflow.information_extractor.agent,
                workflow.evaluator.agent,
                workflow.decision_maker.agent
            ],
            tasks=[extraction_task, evaluation_task, decision_task],
            verbose=True,
            process="sequential"
        )
        print("✅ Crew created")
        
        # Execute workflow
        print("\n🔄 Executing workflow...")
        results = workflow_crew.kickoff()
        
        print(f"\n🔍 Raw results type: {type(results)}")
        print(f"🔍 Raw results: {results}")
        
        if hasattr(results, 'tasks_output'):
            print(f"🔍 Tasks output length: {len(results.tasks_output)}")
            for i, task_output in enumerate(results.tasks_output):
                print(f"🔍 Task {i} output: {task_output}")
                if hasattr(task_output, 'raw'):
                    print(f"🔍 Task {i} raw: {task_output.raw}")
        
        # Test JSON cleaning
        if hasattr(results, 'tasks_output') and len(results.tasks_output) >= 1:
            extraction_result = results.tasks_output[0]
            extraction_text = extraction_result.raw if hasattr(extraction_result, 'raw') else str(extraction_result)
            print(f"\n🔍 Extraction raw text: {extraction_text}")
            
            cleaned_text = workflow._clean_json_response(extraction_text)
            print(f"🔍 Cleaned text: {cleaned_text}")
            
            try:
                parsed_json = json.loads(cleaned_text)
                print(f"🔍 Parsed JSON: {parsed_json}")
                print(f"🔍 JSON keys: {list(parsed_json.keys())}")
            except json.JSONDecodeError as e:
                print(f"❌ JSON parsing failed: {e}")
        
        return True
        
    except Exception as e:
        print(f"❌ Workflow execution debug failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_workflow_execution()
    if success:
        print("\n🎉 Workflow execution debug completed!")
    else:
        print("\n❌ Workflow execution debug failed!")
    
    sys.exit(0 if success else 1)