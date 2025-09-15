#!/usr/bin/env python3
"""
Main application entry point for the AI Investment Evaluator.

This script initializes the Ollama connection, configures the system,
and launches the Gradio web interface for investment project evaluation.
"""

import sys
import os
import logging
from typing import Optional
import gradio as gr
from langchain_ollama import ChatOllama

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def check_ollama_connection() -> bool:
    """
    Check if Ollama is running and the required model is available.
    
    Returns:
        bool: True if Ollama connection is successful, False otherwise
    """
    try:
        logger.info("Checking Ollama connection...")
        
        # Create test LLM instance
        test_llm = ChatOllama(
            model="gemma3n:e2b",
            verbose=False,
            temperature=0.1
        )
        
        # Test with a simple query
        response = test_llm.invoke("Hello")
        
        if response:
            logger.info("✅ Ollama connection successful")
            logger.info(f"Model 'gemma3n:e2b' is available and responding")
            return True
        else:
            logger.error("❌ Ollama responded but with empty response")
            return False
            
    except Exception as e:
        logger.error(f"❌ Ollama connection failed: {str(e)}")
        logger.error("Please ensure:")
        logger.error("1. Ollama is installed and running")
        logger.error("2. The 'gemma3n:e2b' model is available")
        logger.error("3. Run 'ollama pull gemma3n:e2b' if the model is not available")
        return False


def initialize_application() -> bool:
    """
    Initialize the application and check all dependencies.
    
    Returns:
        bool: True if initialization is successful, False otherwise
    """
    logger.info("🚀 Starting AI Investment Evaluator...")
    
    # Check Python version
    if sys.version_info < (3, 8):
        logger.error("❌ Python 3.8 or higher is required")
        return False
    
    logger.info(f"✅ Python version: {sys.version}")
    
    # Check virtual environment
    if hasattr(sys, 'real_prefix') or (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix):
        logger.info("✅ Running in virtual environment")
    else:
        logger.warning("⚠️  Not running in virtual environment - this is not recommended")
    
    # Check required modules
    required_modules = [
        'crewai', 'langchain_ollama', 'scipy', 'matplotlib', 'gradio'
    ]
    
    missing_modules = []
    for module in required_modules:
        try:
            __import__(module)
            logger.info(f"✅ {module} is available")
        except ImportError:
            missing_modules.append(module)
            logger.error(f"❌ {module} is not installed")
    
    if missing_modules:
        logger.error(f"Missing required modules: {', '.join(missing_modules)}")
        logger.error("Please install them using: pip install " + " ".join(missing_modules))
        return False
    
    # Check Ollama connection
    if not check_ollama_connection():
        return False
    
    # Check discount rate configuration
    from models import Config
    try:
        discount_rate = Config.get_discount_rate()
        logger.info(f"✅ Discount rate configured: {discount_rate * 100:.1f}%")
    except Exception as e:
        logger.error(f"❌ Discount rate configuration error: {str(e)}")
        return False
    
    logger.info("✅ Application initialization complete")
    return True


def create_application_interface() -> gr.Interface:
    """
    Create and configure the main application interface.
    
    Returns:
        gr.Interface: Configured Gradio interface
    """
    try:
        from gradio_interface import create_interface
        
        logger.info("Creating Gradio interface...")
        interface = create_interface()
        logger.info("✅ Gradio interface created successfully")
        
        return interface
        
    except Exception as e:
        logger.error(f"❌ Failed to create Gradio interface: {str(e)}")
        raise


def launch_application(
    interface: gr.Interface,
    host: str = "127.0.0.1",
    port: int = 7860,
    share: bool = False,
    debug: bool = False
) -> None:
    """
    Launch the Gradio web interface.
    
    Args:
        interface: Configured Gradio interface
        host: Host address to bind to
        port: Port number to use
        share: Whether to create a public link
        debug: Whether to enable debug mode
    """
    try:
        logger.info(f"🌐 Launching web interface on http://{host}:{port}")
        
        if share:
            logger.info("🔗 Creating public share link...")
        
        if debug:
            logger.info("🐛 Debug mode enabled")
        
        # Launch the interface
        interface.launch(
            server_name=host,
            server_port=port,
            share=share,
            debug=debug,
            show_error=True,
            quiet=False
        )
        
    except Exception as e:
        logger.error(f"❌ Failed to launch application: {str(e)}")
        raise


def shutdown_handler():
    """
    Handle application shutdown gracefully.
    """
    logger.info("🛑 Shutting down AI Investment Evaluator...")
    logger.info("Thank you for using the AI Investment Evaluator!")


def main():
    """
    Main application entry point.
    """
    try:
        # Initialize application
        if not initialize_application():
            logger.error("❌ Application initialization failed")
            sys.exit(1)
        
        # Create interface
        interface = create_application_interface()
        
        # Parse command line arguments for configuration
        import argparse
        parser = argparse.ArgumentParser(description="AI Investment Evaluator")
        parser.add_argument("--host", default="127.0.0.1", help="Host address (default: 127.0.0.1)")
        parser.add_argument("--port", type=int, default=7860, help="Port number (default: 7860)")
        parser.add_argument("--share", action="store_true", help="Create public share link")
        parser.add_argument("--debug", action="store_true", help="Enable debug mode")
        
        args = parser.parse_args()
        
        # Launch application
        try:
            launch_application(
                interface=interface,
                host=args.host,
                port=args.port,
                share=args.share,
                debug=args.debug
            )
        except Exception as e:
            if "Cannot find empty port" in str(e):
                logger.info(f"Port {args.port} is busy, trying port {args.port + 1}")
                launch_application(
                    interface=interface,
                    host=args.host,
                    port=args.port + 1,
                    share=args.share,
                    debug=args.debug
                )
            else:
                raise
        
    except KeyboardInterrupt:
        logger.info("\n🛑 Received interrupt signal")
        shutdown_handler()
        sys.exit(0)
        
    except Exception as e:
        logger.error(f"❌ Application error: {str(e)}")
        shutdown_handler()
        sys.exit(1)


if __name__ == "__main__":
    main()