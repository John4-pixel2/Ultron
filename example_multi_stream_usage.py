"""
Beispiel für Multi-Stream-Automatisierung
Zeigt wie parallele Workflows mit Trigger-System funktionieren
"""
import asyncio
import logging

from src.core.event_bus import Event, EventBus, EventType
from src.core.multi_stream_automation import (
    AutomationStream,
    MultiStreamAutomation,
    StreamPriority,
    create_standard_automation,
)

logging.basicConfig(level=logging.INFO)

async def demo_quality_workflow():
    """Demo-Workflow für Qualitätssicherung"""
    print('🔍 [Quality] Analyzing code quality...')
    await asyncio.sleep(2)
    print('🧪 [Quality] Running tests...')
    await asyncio.sleep(1)
    print('📊 [Quality] Collecting metrics...')
    await asyncio.sleep(0.5)
    print('✅ [Quality] Quality check completed!')

async def demo_learning_workflow():
    """Demo-Workflow für maschinelles Lernen"""
    print('🧠 [Learning] Analyzing patterns...')
    await asyncio.sleep(3)
    print('📚 [Learning] Updating knowledge base...')
    await asyncio.sleep(1)
    print('🎓 [Learning] Learning cycle completed!')

async def demo_refactoring_workflow():
    """Demo-Workflow für Refactoring"""
    print('🔧 [Refactor] Scanning for improvements...')
    await asyncio.sleep(2)
    print('✨ [Refactor] Applying safe changes...')
    await asyncio.sleep(1.5)
    print('🎯 [Refactor] Refactoring completed!')

async def emergency_response_workflow(event):
    """Notfall-Response-Workflow"""
    print(f'🚨 [Emergency] Responding to: {event.data}')
    await asyncio.sleep(1)
    print('🛡️ [Emergency] Emergency response completed!')

async def main():
    """Haupt-Demo-Funktion"""
    print('🚀 Starting Multi-Stream Automation Demo')
    print('=' * 50)
    event_bus = EventBus()
    automation = MultiStreamAutomation(event_bus)
    automation.register_stream(AutomationStream(name='demo_quality', workflow_func=demo_quality_workflow, interval_seconds=10, priority=StreamPriority.HIGH))
    automation.register_stream(AutomationStream(name='demo_learning', workflow_func=demo_learning_workflow, interval_seconds=15, priority=StreamPriority.MEDIUM))
    automation.register_stream(AutomationStream(name='demo_refactoring', workflow_func=demo_refactoring_workflow, interval_seconds=20, priority=StreamPriority.LOW))
    automation.register_beacon_trigger('emergency_alert', emergency_response_workflow)
    automation.register_beacon_trigger('quality_degradation', lambda event: demo_quality_workflow())
    await automation.start_all_streams()
    print('\n🎯 All streams started! Monitoring for 60 seconds...')
    print('📡 Beacon triggers are active')
    print('-' * 50)

    async def send_demo_events():
        await asyncio.sleep(5)
        print('\n🔔 Triggering emergency alert...')
        await event_bus.publish(Event(type=EventType.SYSTEM_ALERT, data={'type': 'emergency_alert', 'severity': 'high'}, source='Demo'))
        await asyncio.sleep(10)
        print('\n⚠️ Triggering quality degradation alert...')
        await event_bus.publish(Event(type=EventType.TASK_FAILED, data={'type': 'quality_degradation', 'score': 6.5}, source='Demo'))
    event_task = asyncio.create_task(send_demo_events())

    async def show_dashboard():
        while True:
            await asyncio.sleep(15)
            print('\n' + '=' * 50)
            print('📊 DASHBOARD UPDATE')
            print('=' * 50)
            dashboard_data = automation.get_dashboard_data()
            print('📊 PAST:')
            print(f'  ✅ Completed: {dashboard_data['past']['completed_executions']}')
            print(f'  📈 Success Rate: {dashboard_data['past']['success_rate']:.1%}')
            print('\n🔄 PRESENT:')
            print(f'  🎯 Active Streams: {dashboard_data['present']['active_streams']}')
            print(f'  🎪 Current Focus: {dashboard_data['present']['current_focus']}')
            print(f'  📊 System Load: {dashboard_data['present']['system_load']:.1%}')
            print('\n🎯 FUTURE:')
            print(f'  ⏳ Queued Tasks: {dashboard_data['future']['queued_tasks']}')
            print(f'  ⏭️ Next Execution: {dashboard_data['future']['next_execution']}')
            print('-' * 50)
    dashboard_task = asyncio.create_task(show_dashboard())
    try:
        await asyncio.sleep(60)
    except KeyboardInterrupt:
        print('\n👋 Received interrupt signal')
    finally:
        print('\n🛑 Stopping all streams...')
        event_task.cancel()
        dashboard_task.cancel()
        await automation.stop_all_streams()
        print('✅ Demo completed!')
if __name__ == '__main__':
    asyncio.run(main())
