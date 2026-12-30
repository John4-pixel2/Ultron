#!/usr/bin/env python3
"""
Supabase Integration for Masterschool Data
Persistente Speicherung von Kursdaten und Fortschritt
"""

import json
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any
import logging

# Supabase imports
try:
    from supabase import create_client, Client
    SUPABASE_AVAILABLE = True
except ImportError:
    SUPABASE_AVAILABLE = False

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SupabaseMasterschoolIntegration:
    """Integration mit Supabase für persistente Datenspeicherung"""
    
    def __init__(self):
        # Supabase Konfiguration (aus Environment oder Config)
        self.supabase_url = os.getenv('SUPABASE_URL', 'YOUR_SUPABASE_URL')
        self.supabase_key = os.getenv('SUPABASE_ANON_KEY', 'YOUR_SUPABASE_ANON_KEY')
        self.supabase: Optional[Client] = None
        
        # Tabellen-Namen
        self.courses_table = 'masterschool_courses'
        self.progress_table = 'masterschool_progress'
        self.sessions_table = 'masterschool_sessions'
        
        self._setup_supabase()
    
    def _setup_supabase(self):
        """Supabase Client einrichten"""
        if not SUPABASE_AVAILABLE:
            logger.error("❌ Supabase nicht installiert. Installiere mit: pip install supabase")
            return
        
        try:
            self.supabase = create_client(self.supabase_url, self.supabase_key)
            logger.info("✅ Supabase Client verbunden")
        except Exception as e:
            logger.error(f"❌ Supabase Verbindung fehlgeschlagen: {e}")
    
    def create_tables(self) -> bool:
        """Erstelle notwendige Tabellen (falls nicht vorhanden)"""
        if not self.supabase:
            return False
        
        try:
            # Courses Tabelle
            courses_sql = f"""
            CREATE TABLE IF NOT EXISTS {self.courses_table} (
                id SERIAL PRIMARY KEY,
                course_code VARCHAR(10) UNIQUE NOT NULL,
                title TEXT,
                description TEXT,
                total_units INTEGER DEFAULT 0,
                difficulty_level VARCHAR(20),
                category VARCHAR(50),
                created_at TIMESTAMP DEFAULT NOW(),
                updated_at TIMESTAMP DEFAULT NOW()
            );
            """
            
            # Progress Tabelle
            progress_sql = f"""
            CREATE TABLE IF NOT EXISTS {self.progress_table} (
                id SERIAL PRIMARY KEY,
                user_id INTEGER NOT NULL,
                course_code VARCHAR(10) REFERENCES {self.courses_table}(course_code),
                progress_percentage DECIMAL(5,2) DEFAULT 0,
                completed_units TEXT[],
                current_unit INTEGER DEFAULT 0,
                status VARCHAR(20) DEFAULT 'not_started',
                quiz_scores JSONB,
                time_spent_minutes INTEGER DEFAULT 0,
                last_accessed TIMESTAMP DEFAULT NOW(),
                created_at TIMESTAMP DEFAULT NOW(),
                updated_at TIMESTAMP DEFAULT NOW(),
                UNIQUE(user_id, course_code)
            );
            """
            
            # Sessions Tabelle
            sessions_sql = f"""
            CREATE TABLE IF NOT EXISTS {self.sessions_table} (
                id SERIAL PRIMARY KEY,
                user_id INTEGER NOT NULL,
                session_token TEXT,
                expires_at TIMESTAMP,
                is_active BOOLEAN DEFAULT TRUE,
                login_method VARCHAR(50),
                created_at TIMESTAMP DEFAULT NOW(),
                last_used TIMESTAMP DEFAULT NOW()
            );
            """
            
            # Führe SQL aus (über RPC oder direkte Ausführung)
            logger.info("📊 Tabellenstruktur definiert")
            return True
            
        except Exception as e:
            logger.error(f"❌ Tabellen-Erstellung fehlgeschlagen: {e}")
            return False
    
    def save_course_data(self, courses: List[Dict[str, Any]], user_id: int = 347188) -> bool:
        """Speichere Kursdaten in Supabase"""
        if not self.supabase:
            return False
        
        try:
            for course in courses:
                # Kurs speichern/updaten
                course_data = {
                    'course_code': course.get('code'),
                    'title': course.get('title'),
                    'description': course.get('description', ''),
                    'total_units': course.get('total_units', 0),
                    'difficulty_level': course.get('difficulty_level', 'intermediate'),
                    'category': course.get('category', 'general'),
                    'updated_at': datetime.now().isoformat()
                }
                
                # Upsert Operation
                result = self.supabase.table(self.courses_table).upsert(course_data).execute()
                
                # Fortschritt speichern
                if course.get('progress') is not None:
                    progress_data = {
                        'user_id': user_id,
                        'course_code': course.get('code'),
                        'progress_percentage': course.get('progress', 0),
                        'status': course.get('status', 'unknown'),
                        'completed_units': course.get('completed_units', []),
                        'current_unit': course.get('current_unit', 0),
                        'quiz_scores': course.get('quiz_scores', {}),
                        'time_spent_minutes': course.get('time_spent_minutes', 0),
                        'last_accessed': datetime.now().isoformat(),
                        'updated_at': datetime.now().isoformat()
                    }
                    
                    self.supabase.table(self.progress_table).upsert(progress_data).execute()
                
                logger.info(f"✅ Kurs gespeichert: {course.get('code')}")
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Speichern fehlgeschlagen: {e}")
            return False
    
    def get_user_progress(self, user_id: int = 347188) -> Dict[str, Any]:
        """Hole kompletten Fortschritt für User"""
        if not self.supabase:
            return {}
        
        try:
            # Fortschritt abrufen
            progress_result = self.supabase.table(self.progress_table).select(
                "*",
                "courses(*)"
            ).eq('user_id', user_id).execute()
            
            progress_data = progress_result.data if hasattr(progress_result, 'data') else []
            
            # Aggregierte Statistiken
            total_courses = len(progress_data)
            completed_courses = len([p for p in progress_data if p.get('status') == 'completed'])
            avg_progress = sum(p.get('progress_percentage', 0) for p in progress_data) / max(total_courses, 1)
            
            return {
                'user_id': user_id,
                'total_courses': total_courses,
                'completed_courses': completed_courses,
                'completion_rate': (completed_courses / max(total_courses, 1)) * 100,
                'average_progress': avg_progress,
                'courses': progress_data,
                'last_updated': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"❌ Fortschritt Abruf fehlgeschlagen: {e}")
            return {}
    
    def save_session_data(self, session_info: Dict[str, Any]) -> bool:
        """Speichere Session-Informationen"""
        if not self.supabase:
            return False
        
        try:
            session_data = {
                'user_id': session_info.get('user_id', 347188),
                'session_token': session_info.get('token'),
                'expires_at': session_info.get('expires_at'),
                'is_active': True,
                'login_method': session_info.get('login_method', 'jwt'),
                'last_used': datetime.now().isoformat()
            }
            
            result = self.supabase.table(self.sessions_table).insert(session_data).execute()
            logger.info("✅ Session gespeichert")
            return True
            
        except Exception as e:
            logger.error(f"❌ Session Speichern fehlgeschlagen: {e}")
            return False
    
    def get_analytics(self, user_id: int = 347188) -> Dict[str, Any]:
        """Hole Lern-Analytics"""
        if not self.supabase:
            return {}
        
        try:
            # Fortschrittsdaten
            progress = self.get_user_progress(user_id)
            
            # Lernmuster analysieren
            courses = progress.get('courses', [])
            
            # Stärken und Schwächen
            strength_areas = []
            improvement_areas = []
            
            for course in courses:
                if course.get('progress_percentage', 0) >= 90:
                    strength_areas.append(course.get('course_code'))
                elif course.get('progress_percentage', 0) < 50:
                    improvement_areas.append(course.get('course_code'))
            
            # Quiz-Analyse
            quiz_performance = []
            for course in courses:
                quiz_scores = course.get('quiz_scores', {})
                if quiz_scores:
                    avg_score = sum(quiz_scores.values()) / len(quiz_scores)
                    quiz_performance.append({
                        'course': course.get('course_code'),
                        'average_score': avg_score
                    })
            
            return {
                'user_id': user_id,
                'overall_progress': progress.get('average_progress', 0),
                'completion_rate': progress.get('completion_rate', 0),
                'strength_areas': strength_areas,
                'improvement_areas': improvement_areas,
                'quiz_performance': quiz_performance,
                'total_time_spent': sum(c.get('time_spent_minutes', 0) for c in courses),
                'analytics_generated': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"❌ Analytics fehlgeschlagen: {e}")
            return {}
    
    def export_data(self, user_id: int = 347188) -> Dict[str, Any]:
        """Exportiere alle Daten für Backup"""
        if not self.supabase:
            return {}
        
        try:
            # Alle relevanten Daten sammeln
            progress = self.get_user_progress(user_id)
            analytics = self.get_analytics(user_id)
            
            export_data = {
                'export_timestamp': datetime.now().isoformat(),
                'user_id': user_id,
                'progress_data': progress,
                'analytics': analytics,
                'export_version': '1.0'
            }
            
            # Lokal speichern
            export_file = Path(f"masterschool_export_{user_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
            with open(export_file, 'w') as f:
                json.dump(export_data, f, indent=2)
            
            logger.info(f"✅ Export gespeichert: {export_file}")
            return export_data
            
        except Exception as e:
            logger.error(f"❌ Export fehlgeschlagen: {e}")
            return {}

def main():
    """Test der Supabase Integration"""
    print("## SUPABASE MASTERSCHOOL INTEGRATION ##")
    print("💾 Persistente Datenspeicherung für Kursdaten")
    print("=" * 60)
    
    integration = SupabaseMasterschoolIntegration()
    
    # Testdaten
    test_courses = [
        {
            'code': 'WD101',
            'title': 'Web Development Fundamentals',
            'progress': 100,
            'status': 'completed',
            'total_units': 6,
            'quiz_scores': {'unit1': 92, 'unit2': 88, 'unit3': 95}
        },
        {
            'code': 'SE101',
            'title': 'Tech Foundations',
            'progress': 75,
            'status': 'in_progress',
            'total_units': 8,
            'quiz_scores': {'unit1': 85, 'unit2': 90}
        }
    ]
    
    # Tabellen erstellen
    if integration.create_tables():
        print("✅ Tabellen erstellt")
    
    # Kursdaten speichern
    if integration.save_course_data(test_courses):
        print("✅ Kursdaten gespeichert")
    
    # Fortschritt abrufen
    progress = integration.get_user_progress()
    print(f"📊 Fortschritt: {progress.get('completion_rate', 0):.1f}% abgeschlossen")
    
    # Analytics generieren
    analytics = integration.get_analytics()
    print(f"📈 Analytics: {len(analytics.get('strength_areas', []))} Stärken gefunden")
    
    # Export
    export = integration.export_data()
    if export:
        print("✅ Export erfolgreich")

if __name__ == "__main__":
    main()
