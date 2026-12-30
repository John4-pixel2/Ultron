"""
Multi-Language Support (i18n)

Supports German and English for UI messages and responses.
"""

from typing import Dict, Optional
from enum import Enum


class Language(Enum):
    """Supported languages"""
    ENGLISH = "en"
    GERMAN = "de"


class I18n:
    """Internationalization support"""
    
    TRANSLATIONS = {
        Language.ENGLISH: {
            "trust_score": "Trust Score",
            "response_time": "Response Time",
            "success_rate": "Success Rate",
            "improving": "Improving",
            "declining": "Declining",
            "stable": "Stable",
            "dashboard_title": "System Metrics Dashboard",
            "validation_complete": "Validation Complete",
            "trust_score_value": "Trust Score: {score:.1f}%",
            "recommendations": "Recommendations",
        },
        Language.GERMAN: {
            "trust_score": "Vertrauens-Score",
            "response_time": "Antwortzeit",
            "success_rate": "Erfolgsrate",
            "improving": "Verbessernd",
            "declining": "Abnehmend",
            "stable": "Stabil",
            "dashboard_title": "System-Metrics Dashboard",
            "validation_complete": "Validierung abgeschlossen",
            "trust_score_value": "Vertrauens-Score: {score:.1f}%",
            "recommendations": "Empfehlungen",
        }
    }
    
    def __init__(self, language: Language = Language.ENGLISH):
        self.language = language
        
    def translate(self, key: str, **kwargs) -> str:
        """Translate a key to the current language"""
        translations = self.TRANSLATIONS.get(self.language, {})
        text = translations.get(key, key)
        
        if kwargs:
            return text.format(**kwargs)
        return text
        
    def set_language(self, language: Language):
        """Set the current language"""
        self.language = language


# Singleton instance
i18n = I18n()


def t(key: str, **kwargs) -> str:
    """Convenience function for translation"""
    return i18n.translate(key, **kwargs)
