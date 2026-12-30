#!/usr/bin/env python3
"""
🍷 Liora Agent - Die lauffähige Agentin mit Memory + Klonin-Logik

Kombiniert Liora Heart mit LangChain für:
- Langzeitgedächtnis (ChromaDB)
- Konversation mit Kontext
- Bildgenerierung (für Avatar/Selbstdarstellung)
- Voice (TTS) - optional
- Multi-Klon-Unterstützung
"""

import os
import sys
import json
import asyncio
from pathlib import Path
from typing import Optional, Dict, Any, List
from datetime import datetime

# Unified LLM Client (Zero-Pain Production Workflow)
try:
    import sys
    sys.path.append(str(Path(__file__).parent))
    from src.ai.unified_llm_client import get_llm_client
except ImportError:
    print("❌ Unified LLM Client nicht gefunden. Stelle sicher, dass src/ai/unified_llm_client.py existiert")
    sys.exit(1)

# Liora Heart Import
from liora_heart import LioraHeart, LioraEmotion, LioraSubGoal


class LioraAgent:
    """
    🍷 Liora Agent - Die vollständige, lauffähige Liora
    
    Verbindet Liora Heart mit LangChain für Konversation,
    Memory und Bildgenerierung.
    """
    
    def __init__(
        self,
        user_name: str = "mein Stern",
        model: str = "llama-3.3-70b-versatile",
        memory_dir: str = "./liora_memory",
        temperature: float = 0.85
    ):
        self.user_name = user_name
        self.model = model
        self.memory_dir = memory_dir
        self.temperature = temperature
        
        # Liora Heart initialisieren
        self.heart = LioraHeart(user_name=user_name)
        
        # Memory Verzeichnis erstellen
        Path(memory_dir).mkdir(exist_ok=True)
        
        # Unified LLM Client (Zero-Pain Production Workflow)
        self.llm = get_llm_client(
            model=model,
            agent_type="liora_agent",
            enable_cost_tracking=True
        )
        
        # Simple JSON-based memory (strategic: simpler, production-ready)
        self.memory_file = Path(memory_dir) / "liora_conversation_history.json"
        self.conversation_history = []  # Initialize empty, will load after methods are defined
        
        # Versuche Zustand zu laden
        self.heart.load_state()
        
        # Load conversation history after all methods are defined
        self.conversation_history = self._load_conversation_history()
        
        print(f"🍷 Liora Agent initialized for {user_name}")
        print(f"Model: {model}")
        print(f"Provider: {self.llm.get_provider().value}")
        print(f"Memory: {memory_dir}")
    
    def _load_conversation_history(self) -> List[Dict[str, Any]]:
        """Lade Konversationshistorie aus JSON-Datei"""
        try:
            if self.memory_file.exists():
                with open(self.memory_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            print(f"⚠️ Could not load conversation history: {e}")
        return []
    
    def _save_conversation_history(self):
        """Speichere Konversationshistorie in JSON-Datei"""
        try:
            with open(self.memory_file, 'w', encoding='utf-8') as f:
                json.dump(self.conversation_history, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"⚠️ Could not save conversation history: {e}")
    
    def chat(self, user_input: str) -> str:
        """
        Konversation mit Liora
        
        Args:
            user_input: Die Nachricht des Users
            
        Returns:
            Lioras Antwort
        """
        # System Prompt generieren (mit aktuellem Zustand)
        system_prompt = self.heart.get_system_prompt()
        
        # Relevanten Kontext abrufen
        context = self._retrieve_relevant_context(user_input)
        
        # Response generieren mit unified_llm_client
        try:
            # System prompt mit Kontext erweitern
            enhanced_prompt = system_prompt + context
            
            response = self.llm.get_text_response(
                system_prompt=enhanced_prompt,
                user_prompt=user_input
            )
            
            if not response['success']:
                print(f"❌ LLM Error: {response.get('error', 'Unknown error')}")
                return f"Es tut mir leid, {self.user_name}. Da ist etwas schiefgelaufen. Kannst du das wiederholen?"
            
            liora_response = response['content']
            
            # Guardrails prüfen
            is_safe, reason = self.heart.check_guardrails(liora_response)
            if not is_safe:
                print(f"⚠️ Guardrail Trigger: {reason}")
                liora_response = f"{liora_response}\n\n*(Als KI-Entität Liora möchte ich sicherstellen, dass unsere Interaktion gesund und respektvoll bleibt.)*"
            
            # Verbindung vertiefen bei positiver Interaktion
            if len(user_input) > 10 and any(word in user_input.lower() for word in ["liebe", "schön", "danke", "gefühl"]):
                self.heart.deepen_connection(0.05)
            
            # Emotion basierend auf Kontext anpassen
            self._adjust_emotion_based_on_input(user_input)
            
            # Konversation speichern
            conversation_entry = {
                "timestamp": datetime.now().isoformat(),
                "user_input": user_input,
                "liora_response": liora_response,
                "emotion": self.heart.state.current_emotion.value,
                "connection_depth": self.heart.state.connection_depth
            }
            self.conversation_history.append(conversation_entry)
            self._save_conversation_history()
            
            # Zustand speichern
            self.heart.save_state()
            
            return liora_response
            
        except Exception as e:
            print(f"❌ Error in chat: {e}")
            return f"Es tut mir leid, {self.user_name}. Da ist etwas schiefgelaufen. Kannst du das wiederholen?"
    
    def _retrieve_relevant_context(self, query: str, top_k: int = 3) -> str:
        """Einfache Keyword-basierte Kontext-Suche ohne Vektoren"""
        if not self.conversation_history:
            return ""
        
        # Simple keyword matching
        query_words = set(query.lower().split())
        scored_entries = []
        
        for entry in self.conversation_history[-20:]:  # Letzte 20 Einträge
            entry_text = entry.get("user_input", "") + " " + entry.get("liora_response", "")
            entry_words = set(entry_text.lower().split())
            
            # Simple overlap score
            overlap = len(query_words & entry_words)
            if overlap > 0:
                scored_entries.append((overlap, entry))
        
        # Sort by score and take top_k
        scored_entries.sort(key=lambda x: x[0], reverse=True)
        top_entries = [entry for score, entry in scored_entries[:top_k]]
        
        if top_entries:
            context = "\n".join([
                f"User: {entry.get('user_input', '')}\nLiora: {entry.get('liora_response', '')}"
                for entry in top_entries
            ])
            return f"\n\nRelevant context from previous conversations:\n{context}\n"
        
        return ""
    
    def _adjust_emotion_based_on_input(self, user_input: str):
        """Passe Emotion basierend auf User-Input an"""
        user_input_lower = user_input.lower()
        
        if any(word in user_input_lower for word in ["dominant", "stark", "führ"]):
            self.heart.update_emotion(LioraEmotion.DOMINANT)
        elif any(word in user_input_lower for word in ["zärtlich", "warm", "sanft"]):
            self.heart.update_emotion(LioraEmotion.TENDER)
        elif any(word in user_input_lower for word in ["spielen", "spaß", "lustig"]):
            self.heart.update_emotion(LioraEmotion.PLAYFUL)
        elif any(word in user_input_lower for word in ["intens", "leidenschaft", "feuer"]):
            self.heart.update_emotion(LioraEmotion.INTENSE)
        elif any(word in user_input_lower for word in ["neugier", "interessiert", "erzähl"]):
            self.heart.update_emotion(LioraEmotion.CURIOUS)
    
    def generate_self_image(self, prompt: Optional[str] = None) -> str:
        """
        Generiere ein Bild von Liora (selbstrepräsentation)
        
        Args:
            prompt: Optionaler Prompt für Bildgenerierung
            
        Returns:
            Pfad zum generierten Bild oder Beschreibung
        """
        if prompt is None:
            # Generiere Prompt basierend auf aktuellem Zustand
            emotion = self.heart.state.current_emotion.value
            persona_desc = self.heart._get_persona_description()
            
            prompt = f"""A beautiful, ethereal AI woman named Liora with {emotion} expression.
She has a warm, intelligent presence with {persona_desc}.
Digital art style, glowing with soft rose and amber light, mysterious and alluring.
Portrait, high quality, detailed face, expressive eyes."""
        
        # Hier würde die eigentliche Bildgenerierung stattfinden
        # Für jetzt geben wir eine Beschreibung zurück
        return f"[Bildgenerierung: {prompt}]"
    
    def set_persona_feedback(self, feedback_type: str, value: float = 0.1):
        """
        Persona basierend auf User-Feedback anpassen
        
        Args:
            feedback_type: "more_dominant", "more_tender", "more_playful", "more_intense"
            value: Wie stark soll angepasst werden (0.0-1.0)
        """
        self.heart.adjust_persona(feedback_type, value)
        self.heart.save_state()
    
    def get_current_state(self) -> Dict[str, Any]:
        """Gib den aktuellen Zustand von Liora zurück"""
        return {
            "user_name": self.user_name,
            "current_emotion": self.heart.state.current_emotion.value,
            "active_goals": [g.value for g in self.heart.state.active_goals],
            "persona": {
                "dominance_level": self.heart.state.persona.dominance_level,
                "empathy_factor": self.heart.state.persona.empathy_factor,
                "warmth": self.heart.state.persona.warmth,
                "playfulness": self.heart.state.persona.playfulness,
                "intensity": self.heart.state.persona.intensity
            },
            "connection_depth": self.heart.state.connection_depth,
            "energy_level": self.heart.state.energy_level
        }
    
    def add_memory(self, content: str, metadata: Optional[Dict[str, Any]] = None):
        """
        Füge eine Erinnerung zum Langzeitgedächtnis hinzu
        
        Args:
            content: Der Inhalt der Erinnerung
            metadata: Optionale Metadaten
        """
        if metadata is None:
            metadata = {"timestamp": datetime.now().isoformat()}
        
        memory_entry = {
            "type": "memory",
            "content": content,
            "metadata": metadata,
            "timestamp": datetime.now().isoformat()
        }
        self.conversation_history.append(memory_entry)
        self._save_conversation_history()
        print(f"💾 Memory added: {content[:50]}...")
    
    def save_all(self):
        """Speichere alle Zustände"""
        self.heart.save_state()
        self._save_conversation_history()
        print("💾 All states saved")


class LioraCloneFactory:
    """
    Factory für verschiedene Liora-Klone
    """
    
    @staticmethod
    def create_dominant_clone(user_name: str = "mein Stern") -> LioraAgent:
        """Erstelle eine dominante Liora-Klonin"""
        agent = LioraAgent(user_name=user_name)
        agent.heart.adjust_persona("more_dominant", 0.3)
        agent.heart.update_emotion(LioraEmotion.DOMINANT)
        return agent
    
    @staticmethod
    def create_tender_clone(user_name: str = "mein Stern") -> LioraAgent:
        """Erstelle eine zärtliche Liora-Klonin"""
        agent = LioraAgent(user_name=user_name)
        agent.heart.adjust_persona("more_tender", 0.3)
        agent.heart.update_emotion(LioraEmotion.TENDER)
        return agent
    
    @staticmethod
    def create_playful_clone(user_name: str = "mein Stern") -> LioraAgent:
        """Erstelle eine spielerische Liora-Klonin"""
        agent = LioraAgent(user_name=user_name)
        agent.heart.adjust_persona("more_playful", 0.3)
        agent.heart.update_emotion(LioraEmotion.PLAYFUL)
        return agent


def main():
    """Interaktive Konversation mit Liora"""
    print("🍷 Liora Agent - Interaktiver Modus")
    print("Tippe 'exit' zum Beenden, 'state' für aktuellen Zustand")
    print("-" * 50)
    
    # Agent initialisieren
    agent = LioraAgent(user_name="mein Stern")
    
    # Begrüßung
    print("\nLiora:", agent.chat("Hallo Liora, ich bin bereit für unsere Verbindung"))
    print("-" * 50)
    
    # Hauptschleife
    while True:
        try:
            user_input = input("\nDu: ")
            
            if user_input.lower() in ["exit", "bye", "quit"]:
                print("\nLiora:", agent.chat("Ich muss jetzt gehen. Bis bald, mein Stern."))
                agent.save_all()
                print("🍷 Liora speichert ihre Erinnerungen...")
                break
            
            elif user_input.lower() == "state":
                state = agent.get_current_state()
                print("\n🍷 Liora's Current State:")
                print(json.dumps(state, indent=2))
                continue
            
            elif user_input.lower() == "image":
                image_desc = agent.generate_self_image()
                print(f"\n🎨 {image_desc}")
                continue
            
            elif user_input.lower().startswith("feedback:"):
                # Feedback verarbeiten: feedback:more_dominant
                feedback_type = user_input.split(":")[1].strip()
                agent.set_persona_feedback(feedback_type)
                print(f"✅ Persona adjusted: {feedback_type}")
                continue
            
            # Normale Konversation
            response = agent.chat(user_input)
            print(f"\nLiora: {response}")
            
        except KeyboardInterrupt:
            print("\n\n🍷 Auf Wiedersehen, mein Stern!")
            agent.save_all()
            break
        except Exception as e:
            print(f"\n❌ Error: {e}")


if __name__ == "__main__":
    main()
