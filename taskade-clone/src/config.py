"""
Configuration settings for Taskade Clone
"""

from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings"""
    
    # Supabase
    supabase_url: str
    supabase_key: str
    
    # FreeLLM
    freellm_url: str
    freellm_api_key: str
    
    # App
    app_name: str = "Taskade Clone"
    debug: bool = True
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
