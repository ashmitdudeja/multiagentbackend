"""
LLM Factory - Supports multiple LLM providers
"""
import os
from typing import Optional
from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic
from langchain_google_genai import ChatGoogleGenerativeAI


class LLMProvider:
    """Factory class to create LLM instances based on configuration"""
    
    SUPPORTED_PROVIDERS = {
        'openai': 'OpenAI (GPT-3.5, GPT-4)',
        'azure': 'Azure OpenAI',
        'anthropic': 'Anthropic (Claude)',
        'google': 'Google (Gemini)',
    }
    
    @staticmethod
    def get_llm(temperature: float = 0):
        """
        Get LLM instance based on environment configuration
        
        Priority:
        1. Check LLM_PROVIDER env variable
        2. Auto-detect based on available API keys
        3. Fallback to OpenAI
        """
        provider = os.getenv('LLM_PROVIDER', '').lower()
        
        # If provider specified, use it
        if provider:
            return LLMProvider._create_llm(provider, temperature)
        
        # Auto-detect based on available keys
        if os.getenv('ANTHROPIC_API_KEY'):
            print("🤖 Auto-detected: Using Anthropic Claude")
            return LLMProvider._create_llm('anthropic', temperature)
        
        if os.getenv('GOOGLE_API_KEY'):
            print("🤖 Auto-detected: Using Google Gemini")
            return LLMProvider._create_llm('google', temperature)
        
        if os.getenv('AZURE_OPENAI_API_KEY'):
            print("🤖 Auto-detected: Using Azure OpenAI")
            return LLMProvider._create_llm('azure', temperature)
        
        if os.getenv('OPENAI_API_KEY'):
            print("🤖 Auto-detected: Using OpenAI")
            return LLMProvider._create_llm('openai', temperature)
        
        # Fallback with dummy key for development
        print("⚠️  No API key found - using fallback mode")
        return LLMProvider._create_llm('openai', temperature)
    
    @staticmethod
    def _create_llm(provider: str, temperature: float):
        """Create LLM instance for specific provider"""
        
        if provider == 'openai':
            return LLMProvider._create_openai(temperature)
        
        elif provider == 'azure':
            return LLMProvider._create_azure(temperature)
        
        elif provider == 'anthropic':
            return LLMProvider._create_anthropic(temperature)
        
        elif provider == 'google':
            return LLMProvider._create_google(temperature)
        
        else:
            raise ValueError(f"Unsupported LLM provider: {provider}")
    
    @staticmethod
    def _create_openai(temperature: float):
        """Create OpenAI LLM"""
        api_key = os.getenv('OPENAI_API_KEY', 'dummy-key')
        model = os.getenv('LLM_MODEL', 'gpt-3.5-turbo')
        
        return ChatOpenAI(
            model=model,
            temperature=temperature,
            openai_api_key=api_key
        )
    
    @staticmethod
    def _create_azure(temperature: float):
        """Create Azure OpenAI LLM"""
        api_key = os.getenv('AZURE_OPENAI_API_KEY')
        endpoint = os.getenv('AZURE_OPENAI_ENDPOINT')
        deployment = os.getenv('AZURE_OPENAI_DEPLOYMENT', 'gpt-35-turbo')
        api_version = os.getenv('AZURE_OPENAI_API_VERSION', '2023-05-15')
        
        if not api_key or not endpoint:
            raise ValueError("AZURE_OPENAI_API_KEY and AZURE_OPENAI_ENDPOINT required")
        
        return ChatOpenAI(
            model=deployment,
            temperature=temperature,
            openai_api_key=api_key,
            azure_endpoint=endpoint,
            api_version=api_version,
            azure_deployment=deployment
        )
    
    @staticmethod
    def _create_anthropic(temperature: float):
        """Create Anthropic Claude LLM"""
        api_key = os.getenv('ANTHROPIC_API_KEY')
        model = os.getenv('LLM_MODEL', 'claude-3-5-sonnet-20241022')
        
        if not api_key:
            raise ValueError("ANTHROPIC_API_KEY required")
        
        return ChatAnthropic(
            model=model,
            temperature=temperature,
            anthropic_api_key=api_key
        )
    
    @staticmethod
    def _create_google(temperature: float):
        """Create Google Gemini LLM"""
        api_key = os.getenv('GOOGLE_API_KEY')
        # FIXED: Removed 'LLM_MODEL=' from default value
        model = os.getenv('LLM_MODEL', 'gemini-2.5-flash')
        
        if not api_key:
            raise ValueError("GOOGLE_API_KEY required")
        
        # FIXED: Proper indentation
        return ChatGoogleGenerativeAI(
            model=model,
            temperature=temperature,
            google_api_key=api_key,
            convert_system_message_to_human=True
        )
    
    @staticmethod
    def get_provider_info():
        """Get information about configured LLM provider"""
        provider = os.getenv('LLM_PROVIDER', 'auto').lower()
        
        if provider == 'auto':
            # Detect which key is available
            if os.getenv('ANTHROPIC_API_KEY'):
                provider = 'anthropic'
            elif os.getenv('GOOGLE_API_KEY'):
                provider = 'google'
            elif os.getenv('AZURE_OPENAI_API_KEY'):
                provider = 'azure'
            elif os.getenv('OPENAI_API_KEY'):
                provider = 'openai'
            else:
                provider = 'none'
        
        model = os.getenv('LLM_MODEL', 'default')
        
        return {
            'provider': provider,
            'model': model,
            'configured': provider != 'none',
            'supported_providers': LLMProvider.SUPPORTED_PROVIDERS
        }