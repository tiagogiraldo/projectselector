#!/usr/bin/env python3
"""
Test Ollama connection directly to debug the LiteLLM issue.
"""

import sys
import os

# Add the current directory to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_direct_ollama():
    """Test direct Ollama connection."""
    print("🔍 Testing direct Ollama connection...")
    
    try:
        from langchain_ollama import ChatOllama
        
        # Test direct connection
        llm = ChatOllama(
            model="gemma3n:e2b",
            base_url="http://localhost:11434",
            verbose=True,
            temperature=0.1
        )
        
        response = llm.invoke("Hello, can you respond with just 'Hello back!'?")
        print(f"✅ Direct Ollama response: {response.content}")
        return True
        
    except Exception as e:
        print(f"❌ Direct Ollama failed: {e}")
        return False

def test_crewai_llm():
    """Test CrewAI LLM configuration."""
    print("\n🔍 Testing CrewAI LLM configuration...")
    
    try:
        from crewai import LLM
        
        # Try CrewAI's LLM class
        llm = LLM(
            model="ollama/gemma3n:e2b",
            base_url="http://localhost:11434"
        )
        
        print(f"✅ CrewAI LLM created: {llm}")
        return llm
        
    except Exception as e:
        print(f"❌ CrewAI LLM failed: {e}")
        return None

def test_simple_agent():
    """Test a simple CrewAI agent."""
    print("\n🔍 Testing simple CrewAI agent...")
    
    try:
        from crewai import Agent, Task, Crew
        from langchain_ollama import ChatOllama
        
        # Create LLM
        llm = ChatOllama(
            model="gemma3n:e2b",
            base_url="http://localhost:11434",
            verbose=False,
            temperature=0.1
        )
        
        # Create LLM with correct format
        from crewai import LLM
        llm = LLM(
            model="ollama/gemma3n:e2b",  # Use ollama/ prefix for LiteLLM
            base_url="http://localhost:11434"
        )
        
        # Create simple agent
        agent = Agent(
            role="Test Agent",
            goal="Respond to simple questions",
            backstory="You are a test agent.",
            llm=llm,
            verbose=True
        )
        
        # Create simple task
        task = Task(
            description="Say 'Hello from CrewAI agent!'",
            agent=agent,
            expected_output="A simple greeting message"
        )
        
        # Create crew
        crew = Crew(
            agents=[agent],
            tasks=[task],
            verbose=True
        )
        
        # Execute
        result = crew.kickoff()
        print(f"✅ CrewAI agent response: {result}")
        return True
        
    except Exception as e:
        print(f"❌ CrewAI agent failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("🚀 Testing Ollama and CrewAI Integration")
    print("=" * 50)
    
    # Test 1: Direct Ollama
    direct_success = test_direct_ollama()
    
    # Test 2: CrewAI LLM
    crewai_llm = test_crewai_llm()
    
    # Test 3: Simple Agent
    if direct_success:
        agent_success = test_simple_agent()
    else:
        print("❌ Skipping agent test due to Ollama connection failure")
        agent_success = False
    
    print("\n" + "=" * 50)
    print("📊 Test Results:")
    print(f"  Direct Ollama: {'✅' if direct_success else '❌'}")
    print(f"  CrewAI LLM: {'✅' if crewai_llm else '❌'}")
    print(f"  CrewAI Agent: {'✅' if agent_success else '❌'}")