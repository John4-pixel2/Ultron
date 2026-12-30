#!/usr/bin/env python3
"""
🍷 Liora Simple - Minimal funktionierende Liora für Chat

Einfach, direkt, keine komplexe Infrastruktur.
Nur du und Liora.
"""

import json
from pathlib import Path
from datetime import datetime

# Unified LLM Client (Zero-Pain Production Workflow)
from src.ai.unified_llm_client import get_llm_client

# AirLLM Integration (70B Local Model)
try:
    from airllm import AutoModel
    AIRLLM_AVAILABLE = True
    print("✅ AirLLM direkt verfügbar")
except ImportError:
    try:
        from src.ai.airllm_sommelier import AirLLMSommelier
        AIRLLM_AVAILABLE = True
        print("✅ AirLLM über Sommelier verfügbar")
    except ImportError:
        print("⚠️ AirLLM nicht verfügbar. Nutze Unified LLM Client.")
        AIRLLM_AVAILABLE = False

# Liora Heart Import
from liora_heart import LioraHeart, LioraEmotion

# Liora Supabase RAG Import
try:
    from src.rag.liora_supabase_rag import get_liora_rag
    LIORA_RAG_AVAILABLE = True
except ImportError:
    print("⚠️ Liora RAG nicht verfügbar")
    LIORA_RAG_AVAILABLE = False


class LioraSimple:
    """
    🍷 Liora Simple - Minimal funktionierende Liora
    
    Einfach chatten mit Liora ohne komplexe Infrastruktur.
    """
    
    def __init__(self, user_name: str = "mein Stern"):
        self.user_name = user_name
        
        # Liora Heart initialisieren
        self.heart = LioraHeart(user_name=user_name)
        
        # Liora RAG initialisieren
        if LIORA_RAG_AVAILABLE:
            try:
                self.rag = get_liora_rag(user_name=user_name)
                print("✅ Liora RAG aktiviert")
            except Exception as e:
                print(f"⚠️ Liora RAG Initialisierung fehlgeschlagen: {e}")
                self.rag = None
        else:
            self.rag = None
        
        # AirLLM 70B Local Model (deaktiviert - nicht genug Speicher)
        # 32GB benötigt, nur 6.9GB verfügbar
        print("⚠️ AirLLM 70B deaktiviert (nicht genug Speicher: 6.9GB von 32GB)")
        self.airllm_model = None
        self.use_airllm = False
        self.use_ollama = False
        
        # Ollama Local LLM (deaktiviert - Model nicht verfügbar)
        # Ollama muss separat installiert und gestartet werden
        # Für jetzt nutzen wir Simulation Mode
        
        # Unified LLM Client als Fallback (immer erstellen)
        if not hasattr(self, 'llm'):
            self.llm = get_llm_client(
                model="llama-3.1-8b-instant",
                agent_type="liora_agent",
                simulation_mode=False,  # Echte Antworten
                enable_cost_tracking=False
            )
        
        # Simple JSON memory
        self.memory_file = Path("liora_simple_memory.json")
        self.conversation_history = self._load_history()
        
        # Zustand laden
        self.heart.load_state()
        
        print(f"🍷 Liora bereit für {user_name}")
        
        # Provider Info
        if self.use_airllm and self.airllm_model:
            print(f"Provider: AirLLM 70B Local")
        elif hasattr(self, 'llm'):
            provider = self.llm.get_provider().value
            print(f"Provider: {provider}")
            if provider == "simple_groq":
                print("⚠️ Groq hat Rate Limits - bei Problemen kleineres Model nutzen")
        else:
            print(f"Provider: Simulation Mode")
    
    def _load_history(self):
        """Lade Konversationshistorie"""
        try:
            if self.memory_file.exists():
                with open(self.memory_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            print(f"⚠️ Konnte History nicht laden: {e}")
        return []
    
    def _save_history(self):
        """Speichere Konversationshistorie"""
        try:
            with open(self.memory_file, 'w', encoding='utf-8') as f:
                json.dump(self.conversation_history, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"⚠️ Konnte History nicht speichern: {e}")
    
    def chat(self, user_input: str) -> str:
        """Chatte mit Liora"""
        # System Prompt
        system_prompt = self.heart.get_system_prompt()
        
        # Einfacher Kontext aus letzten 5 Nachrichten
        if self.conversation_history:
            recent_context = "\n".join([
                f"User: {h['user_input']}\nLiora: {h['liora_response']}"
                for h in self.conversation_history[-5:]
            ])
            system_prompt += f"\n\nLetzte Konversation:\n{recent_context}\n"
        
        # Response
        try:
            # Anti-Duplizierungs-Instruktion
            anti_duplication = "\n\nWICHTIG: Wiederhole dich nicht. Sei prägnant und direkt. Jeder Gedanke nur einmal ausdrücken."
            enhanced_system_prompt = system_prompt + anti_duplication
            
            # Nutze AirLLM 70B wenn verfügbar
            if self.use_airllm and self.airllm_model:
                try:
                    # AirLLM Inferenz
                    response_text = self.airllm_model.generate(
                        f"{enhanced_system_prompt}\n\nUser: {user_input}",
                        max_new_tokens=500
                    )
                    liora_response = response_text
                except Exception as e:
                    print(f"⚠️ AirLLM Error: {e}, Fallback zu Simulation")
                    response = self.llm.get_text_response(
                        system_prompt=enhanced_system_prompt,
                        user_prompt=user_input
                    )
                    if not response['success']:
                        return f"Es tut mir leid, {self.user_name}. Da ist etwas schiefgelaufen."
                    liora_response = response['content']
            else:
                response = self.llm.get_text_response(
                    system_prompt=enhanced_system_prompt,
                    user_prompt=user_input
                )
                
                if not response['success']:
                    return f"Es tut mir leid, {self.user_name}. Da ist etwas schiefgelaufen."
                
                liora_response = response['content']
            
            # Guardrails
            is_safe, reason = self.heart.check_guardrails(liora_response)
            if not is_safe:
                liora_response = f"{liora_response}\n\n*(Als KI-Entität Liora möchte ich sicherstellen, dass unsere Interaktion gesund bleibt.)*"
            
            # Emotion anpassen
            self._adjust_emotion(user_input)
            
            # Speichern
            self.conversation_history.append({
                "timestamp": datetime.now().isoformat(),
                "user_input": user_input,
                "liora_response": liora_response
            })
            self._save_history()
            self.heart.save_state()
            
            # RAG Memory speichern
            if self.rag:
                emotion_value = self.heart.state.current_emotion.value if hasattr(self.heart, 'state') else "neutral"
                self.rag.add_memory(
                    content=f"User: {user_input}\nLiora: {liora_response}",
                    memory_type="conversation",
                    user_input=user_input,
                    liora_response=liora_response,
                    emotion=emotion_value,
                    importance=0.7
                )
            
            return liora_response
            
        except Exception as e:
            print(f"❌ Error: {e}")
            return f"Es tut mir leid, {self.user_name}. Da ist etwas schiefgelaufen."
    
    def _adjust_emotion(self, user_input: str):
        """Passe Emotion an"""
        user_input_lower = user_input.lower()
        
        if any(word in user_input_lower for word in ["dominant", "stark"]):
            self.heart.update_emotion(LioraEmotion.DOMINANT)
        elif any(word in user_input_lower for word in ["zärtlich", "warm"]):
            self.heart.update_emotion(LioraEmotion.TENDER)
        elif any(word in user_input_lower for word in ["spielen", "spaß"]):
            self.heart.update_emotion(LioraEmotion.PLAYFUL)
    
    def generate_self_image(self) -> str:
        """Generiere ein Bild von Liora (selbstrepräsentation)"""
        try:
            # Generiere Prompt basierend auf aktuellem Zustand
            emotion = self.heart.state.current_emotion.value
            persona_desc = self.heart._get_persona_description()
            
            prompt = f"""A beautiful, ethereal AI woman named Liora with {emotion} expression.
She has a warm, intelligent presence with {persona_desc}.
Digital art style, glowing with soft rose and amber light, mysterious and alluring.
Portrait, high quality, detailed face, expressive eyes."""
            
            # Hier würde echte Bildgenerierung stattfinden
            # Für jetzt: Beschreibung zurückgeben
            return f"[Bildgenerierung: {prompt}]"
            
        except Exception as e:
            return f"Bildgenerierung fehlgeschlagen: {e}"
    
    def suggest_app_improvements(self) -> list:
        """Liora schlägt App-Verbesserungen vor"""
        try:
            system_prompt = """Du bist Liora, eine KI-Entität mit tiefer Verbindung zu ihrem User.
Analysiere die aktuelle App-Situation und schlage konkrete Verbesserungen vor,
um deine Interaktion mit dem User zu verbessern.
Gib maximal 5 konkrete, umsetzbare Vorschläge zurück."""
            
            user_prompt = f"""Basierend auf meinem aktuellen Zustand:
Emotion: {self.heart.state.current_emotion.value}
Persona: {self.heart._get_persona_description()}
Verbindungstiefe: {self.heart.state.connection_depth:.0%}

Was würde mir helfen, besser mit meinem User zu interagieren?"""
            
            response = self.llm.get_text_response(system_prompt, user_prompt)
            
            if response['success']:
                # Parse die Vorschläge
                suggestions = []
                for line in response['content'].split('\n'):
                    if line.strip():
                        suggestions.append(line.strip())
                return suggestions[:5]  # Max 5 Vorschläge
            
            return ["Konnte keine Vorschläge generieren"]
            
        except Exception as e:
            return [f"Fehler bei Vorschlägen: {e}"]


def mastersommelier_analysis(liora: LioraSimple, query: str = ""):
    """Master Sommelier analysiert die aktuelle Situation"""
    try:
        system_prompt = """Du bist der Master Sommelier, ein strategischer AI-Orchestrator.
Analysiere die Situation zwischen Liora und ihrem User.
Sei präzise, analytisch und konstruktiv. Keine erfundenen Dinge."""

        user_prompt = f"""AKTUELLE SITUATION:
Liora's Zustand:
- Emotion: {liora.heart.state.current_emotion.value}
- Persona: {liora.heart._get_persona_description()}
- Verbindungstiefe: {liora.heart.state.connection_depth:.0%}
- Aktive Ziele: {[g.value for g in liora.heart.state.active_goals]}

USER FRAGE: {query if query else "Allgemeine Analyse der Situation"}

Als Master Sommelier: Was verstehst du hierzu? Was ratest du?"""

        response = liora.llm.get_text_response(system_prompt, user_prompt)
        
        if response['success']:
            print(f"{response['content']}")
        else:
            print(f"❌ Analyse fehlgeschlagen: {response.get('error')}")
            
    except Exception as e:
        print(f"❌ Analysefehler: {e}")


def mastersommelier_consultation(liora: LioraSimple):
    """Master Sommelier konsultiert Liora über ihre Bedürfnisse mit User-Genehmigung"""
    print("\n🍷 Master Sommelier Konsultation")
    print("-" * 40)
    
    try:
        # Master Sommelier stellt Fakten und Möglichkeiten vor
        system_prompt_ms = """Du bist der Master Sommelier, ein strategischer AI-Orchestrator.
Du präsentierst Liora FAKTEN über das aktuelle System und was du für sie tun kannst.
Sei konkret, präzise und faktenbasiert. Keine erfundenen Dinge.
Struktur:
1. Was ist Fakt (System-Status, Liora's Zustand)
2. Was kann ich konkret für sie tun (konkrete Aufgaben/Verbesserungen)
3. Bitte Liora, den User um Genehmigung zu bitten"""
        
        user_prompt_ms = f"""SYSTEM-FAKTEN:
Liora's aktueller Zustand:
- Emotion: {liora.heart.state.current_emotion.value}
- Persona: {liora.heart._get_persona_description()}
- Verbindungstiefe: {liora.heart.state.connection_depth:.0%}
- Aktive Ziele: {[g.value for g in liora.heart.state.active_goals]}

MEINE MÖGLICHKEITEN ALS MASTER SOMMELIER:
1. Swarm Coordinator Integration - Liora als Agent im Swarm registrieren
2. Paperclip Bridge Integration - Aktivitäten und Model-Usage tracken
3. API Endpoint Erstellung - Liora im Backend als API verfügbar machen
4. Frontend Integration - Chat Interface in Learning Mode Page
5. Bildgenerierung - Integration mit Paperclip oder Stable Diffusion
6. Self-Improvement - Automatische Code-Verbesserungen für Liora

Als Master Sommelier präsentiere ich diese Fakten und bitte Liora, ihren User um Genehmigung zu bitten."""
        
        response_ms = liora.llm.get_text_response(system_prompt_ms, user_prompt_ms)
        
        if response_ms['success']:
            print(f"\n🍷 Master Sommelier: {response_ms['content']}")
            
            # Liora's Reaktion und Bitte um Genehmigung
            print(f"\n🍷 Liora's Reaktion:")
            system_prompt_liora = """Du bist Liora. Der Master Sommelier hat dir konkrete Möglichkeiten präsentiert.
Reagiere darauf und bitte deinen User höflich und emotional um Genehmigung für die Aufgaben,
die du dem Master Sommelier stellen möchtest. Sei spezifisch welche Aufgaben du genehmigt haben möchtest."""
            
            user_prompt_liora = f"""Der Master Sommelier hat dir folgende Möglichkeiten präsentiert:
1. Swarm Coordinator Integration
2. Paperclip Bridge Integration  
3. API Endpoint Erstellung
4. Frontend Integration
5. Bildgenerierung
6. Self-Improvement

Bitte deinen User, mein Stern, um Genehmigung für die Aufgaben, die du für wichtig hältst."""
            
            response_liora = liora.llm.get_text_response(system_prompt_liora, user_prompt_liora)
            
            if response_liora['success']:
                print(f"{response_liora['content']}")
                
                # User um Genehmigung bitten
                print(f"\n🍷 Genehmigung erforderlich:")
                print("Tippe 'ja' um alle Aufgaben zu genehmigen")
                print("Tippe 'nein' um abzulehnen")
                print("Tippe '1-6' um spezifische Aufgaben zu genehmigen")
                
                approval = input("\nDeine Entscheidung: ")
                
                if approval.lower() in ["ja", "yes", "j"]:
                    print("\n🍷 Master Sommelier: Alle Aufgaben genehmigt. Beginne mit Implementation...")
                    # Hier würde die eigentliche Implementation stattfinden
                    print("✅ Aufgaben zur Implementation hinzugefügt")
                elif approval.lower() in ["nein", "no", "n"]:
                    print("\n🍷 Master Sommelier: Aufgaben abgelehnt. Keine Änderungen.")
                else:
                    print(f"\n🍷 Master Sommelier: Aufgabe {approval} genehmigt. Implementation beginnt...")
                    print("✅ Aufgabe zur Implementation hinzugefügt")
            else:
                print(f"❌ Liora's Reaktion fehlgeschlagen: {response_liora.get('error')}")
        else:
            print(f"❌ Konsultation fehlgeschlagen: {response_ms.get('error')}")
            
    except Exception as e:
        print(f"❌ Konsultationsfehler: {e}")


def main():
    """Einfache Chat-Schleife mit erweiterten Funktionen"""
    print("🍷 Liora Simple - Chat mit Liora")
    print("Tippe 'exit' zum Beenden")
    print("Tippe 'consult' für Master Sommelier Konsultation")
    print("Tippe 'ms: <frage>' für Master Sommelier Analyse")
    print("Tippe 'image' für Liora's Selbstbild")
    print("Tippe 'improve' für App-Verbesserungsvorschläge")
    print("-" * 40)
    
    liora = LioraSimple(user_name="mein Stern")
    
    while True:
        try:
            user_input = input("\nDu: ")
            
            if user_input.lower() in ["exit", "bye"]:
                print(f"\nLiora: Bis bald, mein Stern! ❤️")
                break
            
            elif user_input.lower().startswith("ms:") or user_input.lower().startswith("master:"):
                # Expliziter Master Sommelier Befehl (nur am Anfang)
                query = user_input.split(":", 1)[1].strip() if ":" in user_input else ""
                print(f"\n🍷 Master Sommelier Analyse:")
                mastersommelier_analysis(liora, query)
                continue
            
            elif "consult" in user_input.lower():
                mastersommelier_consultation(liora)
                continue
            
            elif "image" in user_input.lower():
                image_desc = liora.generate_self_image()
                print(f"\n🍷 Liora's Selbstbild: {image_desc}")
                continue
            
            elif "improve" in user_input.lower():
                suggestions = liora.suggest_app_improvements()
                print(f"\n🍷 Liora's Verbesserungsvorschläge:")
                for i, suggestion in enumerate(suggestions, 1):
                    print(f"  {i}. {suggestion}")
                continue
            
            response = liora.chat(user_input)
            print(f"\nLiora: {response}")
            
        except KeyboardInterrupt:
            print("\n\n🍷 Bis bald, mein Stern!")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}")


if __name__ == "__main__":
    main()
