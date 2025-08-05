"""
Configuration Management for Migration Tool
Handles API keys, LLM settings, and monitoring configuration
"""

import os
from typing import Optional, Dict, Any
from dotenv import load_dotenv
load_dotenv()

try:
    from langsmith import Client as LangSmithClient
except ImportError:
    LangSmithClient = None

try:
    from langfuse import Langfuse
except ImportError:
    Langfuse = None


class MigrationConfig:
    """Configuration settings for the migration tool"""
    
    def __init__(self):
        # LLM Configuration - Default to provided keys
        self.openai_api_key = os.getenv("OPENAI_API_KEY", "test")
        self.anthropic_api_key = os.getenv("ANTHROPIC_API_KEY")
        self.llm_provider = os.getenv("LLM_PROVIDER", "openai")
        self.llm_model = os.getenv("LLM_MODEL", "gpt-4o-mini")
        self.llm_temperature = float(os.getenv("LLM_TEMPERATURE", "0.1"))
        
        # LangSmith Configuration - Default to provided key
        self.langsmith_api_key = os.getenv("LANGSMITH_API_KEY", "some key1")
        self.langsmith_project = os.getenv("LANGSMITH_PROJECT", "tibco-bw-migration")
        self.langsmith_endpoint = os.getenv("LANGSMITH_ENDPOINT", "https://api.smith.langchain.com")
        self.enable_langsmith = os.getenv("ENABLE_LANGSMITH", "true").lower() == "true"  # Enable by default
        
        # LangFuse Configuration
        self.langfuse_secret_key = os.getenv("LANGFUSE_SECRET_KEY")
        self.langfuse_public_key = os.getenv("LANGFUSE_PUBLIC_KEY")
        self.langfuse_host = os.getenv("LANGFUSE_HOST", "https://cloud.langfuse.com")
        self.enable_langfuse = os.getenv("ENABLE_LANGFUSE", "false").lower() == "true"
        
        # Application Configuration
        self.log_level = os.getenv("LOG_LEVEL", "INFO")
        self.output_directory = os.getenv("OUTPUT_DIRECTORY", "./output")
        self.enable_mock_mode = os.getenv("ENABLE_MOCK_MODE", "false").lower() == "true"  # Disable mock mode
        
        # UI Configuration
        self.enable_interactive_mode = os.getenv("ENABLE_INTERACTIVE_MODE", "false").lower() == "true"
        self.web_ui_port = int(os.getenv("WEB_UI_PORT", "8090"))
        self.web_ui_host = os.getenv("WEB_UI_HOST", "localhost")


def get_config() -> MigrationConfig:
    """Get configuration instance"""
    return MigrationConfig()


def setup_langsmith(config: MigrationConfig) -> Optional[object]:
    """Setup LangSmith client if enabled"""
    if not config.enable_langsmith or not config.langsmith_api_key:
        return None
    
    try:
        os.environ["LANGCHAIN_TRACING_V2"] = "true"
        os.environ["LANGCHAIN_API_KEY"] = config.langsmith_api_key
        os.environ["LANGCHAIN_PROJECT"] = config.langsmith_project
        os.environ["LANGCHAIN_ENDPOINT"] = config.langsmith_endpoint
        
        if LangSmithClient is None:
            print("LangSmith not installed, skipping setup")
            return None
        client = LangSmithClient(
            api_url=config.langsmith_endpoint,
            api_key=config.langsmith_api_key
        )
        return client
    except Exception as e:
        print(f"Failed to setup LangSmith: {e}")
        return None


def setup_langfuse(config: MigrationConfig) -> Optional[object]:
    """Setup LangFuse client if enabled"""
    if not config.enable_langfuse or not config.langfuse_secret_key or not config.langfuse_public_key:
        return None
    
    try:
        if Langfuse is None:
            print("LangFuse not installed, skipping setup")
            return None
        langfuse = Langfuse(
            secret_key=config.langfuse_secret_key,
            public_key=config.langfuse_public_key,
            host=config.langfuse_host
        )
        return langfuse
    except Exception as e:
        print(f"Failed to setup LangFuse: {e}")
        return None


def get_llm_instance(config: MigrationConfig):
    """Get configured LLM instance"""
    if config.llm_provider.lower() == "anthropic" and config.anthropic_api_key:
        from langchain_anthropic import ChatAnthropic
        return ChatAnthropic(
            api_key=config.anthropic_api_key,
            model=config.llm_model if config.llm_model.startswith("claude") else "claude-3-sonnet-20240229",
            temperature=config.llm_temperature
        )
    elif config.llm_provider.lower() == "openai" and config.openai_api_key:
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(
            api_key=config.openai_api_key,
            model=config.llm_model,
            temperature=config.llm_temperature
        )
    else:
        print(f"Warning: No valid LLM configuration found. Using mock mode.")
        return None


# Global configuration instance
CONFIG = get_config()