"""
Direkter Test der Groq-Kommunikation über die AgentFactory.
Zeigt, wie man mit Groq interagieren kann.
"""
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
from src.ai.agent_factory import AgentFactory
from src.ai.agent_types import AgentType


def test_groq_direct():
    """Teste direkte Kommunikation mit Groq."""
    print('=' * 60)
    print('🚀 Groq Kommunikationstest')
    print('=' * 60)
    print('\n1️⃣ Initialisiere AgentFactory...')
    factory = AgentFactory()
    print(f'\n2️⃣ Verfügbare Clients: {len(factory.available_clients)}')
    for client_info in factory.available_clients:
        print(f'   - {client_info['name']}: {client_info['instance'].model}')
        print(f'     Simulation Mode: {client_info.get('simulation_mode', False)}')
    print('\n3️⃣ Teste direkte Groq-Kommunikation...')
    groq_client = None
    for client_info in factory.available_clients:
        if 'Groq' in client_info['name']:
            groq_client = client_info['instance']
            break
    if groq_client:
        print(f'   ✅ Groq Client gefunden: {groq_client.model}')
        response = groq_client.get_text_response(system_prompt='Du bist ein hilfreicher Assistent für Python-Entwicklung.', user_prompt='Erkläre in einem Satz, was eine Factory Pattern ist.')
        if response['success']:
            print(f'\n   📝 Antwort von Groq:')
            print(f'   {response['content']}')
            print(f'\n   Model: {response.get('model', 'unknown')}')
            if 'simulation_mode' in response:
                print(f'   ⚠️  Simulation Mode: {response['simulation_mode']}')
        else:
            print(f'   ❌ Fehler: {response.get('error', 'Unknown error')}')
    else:
        print('   ❌ Kein Groq Client verfügbar')
    print('\n4️⃣ Teste Kommunikation über Developer Agent...')
    agents = factory.create_agents()
    if AgentType.DEVELOPER in agents:
        developer = agents[AgentType.DEVELOPER]
        print(f'   ✅ Developer Agent erstellt')
        print(f'   Verfügbare Clients: {len(developer.clients)}')
        print('\n   💡 Developer Agent ist bereit für Aufgaben!')
    print('\n' + '=' * 60)
    print('✅ Test abgeschlossen!')
    print('=' * 60)

def test_groq_with_task():
    """Teste Groq mit einer konkreten Aufgabe."""
    print('\n' + '=' * 60)
    print('🎯 Groq Task-Test')
    print('=' * 60)
    factory = AgentFactory()
    try:
        client = factory.get_client(purpose='code_generation', priority='balanced')
        print(f'\n✅ Client ausgewählt: {client.client_name} ({client.model})')
        response = client.get_text_response(system_prompt='Du bist ein Python-Experte.', user_prompt='Schreibe eine Python-Funktion, die prüft, ob eine Zahl eine Primzahl ist.')
        if response['success']:
            print(f'\n📝 Antwort:\n')
            print(response['content'])
        else:
            print(f'\n❌ Fehler: {response.get('error')}')
    except Exception as e:
        print(f'\n❌ Fehler beim Client-Zugriff: {e}')

def show_health_summary():
    """Zeige Gesundheitsstatus aller Clients."""
    print('\n' + '=' * 60)
    print('🏥 Client Health Summary')
    print('=' * 60)
    factory = AgentFactory()
    health = factory.get_health_summary()
    for client_name, status in health.items():
        print(f'\n{client_name}:')
        print(f'  Status: {status.get('status', 'unknown')}')
        print(f'  Model: {status.get('model', 'unknown')}')
        print(f'  Simulation Mode: {status.get('simulation_mode', False)}')
        print(f'  Latency: {status.get('latency', 'N/A')}')
if __name__ == '__main__':
    print('\n🤖 Groq Communication Test Suite\n')
    test_groq_direct()
    test_groq_with_task()
    show_health_summary()
    print('\n' + '=' * 60)
    print('💡 Nächste Schritte:')
    print('=' * 60)
    print('1. Setze GROQ_API_KEY in .env für echte API-Calls')
    print('2. Starte das Dashboard: streamlit run src/dashboard/swarm_dashboard.py')
    print('3. Starte den Supervisor: python -m src.ai_swarm_supervisor.supervisor')
    print('=' * 60 + '\n')
