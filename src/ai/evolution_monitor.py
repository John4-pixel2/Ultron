import asyncio
import logging
from datetime import datetime, timedelta
from typing import Any, Dict, Optional


class EvolutionMonitor:

    def __init__(self, learning_agent):
        self.learning_agent = learning_agent
        self.logger = logging.getLogger(__name__)
        self.metrics = {'patterns_learned': 0, 'solutions_applied': 0, 'successful_fixes': 0, 'failed_fixes': 0, 'start_time': datetime.utcnow().isoformat(), 'last_analysis': None}
        self.logger.info('EvolutionMonitor initialized')

    async def start_monitoring(self):
        """Start the periodic monitoring task"""
        self.logger.info('Starting evolution monitor')
        try:
            while True:
                try:
                    self.logger.debug('Running performance analysis')
                    await self._analyze_performance()
                    self.logger.debug('Suggesting improvements')
                    await self._suggest_improvements()
                    self.metrics['last_analysis'] = datetime.utcnow().isoformat()
                    self.logger.debug(f'Analysis complete at {self.metrics['last_analysis']}')
                except Exception as e:
                    self.logger.error(f'Error in monitoring cycle: {str(e)}')
                await asyncio.sleep(3600)
        except asyncio.CancelledError:
            self.logger.info('Monitoring task cancelled')
            raise
        except Exception as e:
            self.logger.error(f'Fatal error in monitoring task: {str(e)}')
            raise

    async def _analyze_performance(self):
        """Analyze system performance and learn from it"""
        try:
            self.logger.info('Analyzing system performance...')
            knowledge = getattr(self.learning_agent, 'knowledge_base', {})
            self.metrics['patterns_learned'] = len(knowledge.get('patterns', []))
            self.logger.debug(f'Found {self.metrics['patterns_learned']} patterns')
        except Exception as e:
            self.logger.error(f'Error in _analyze_performance: {str(e)}')
            raise

    async def _suggest_improvements(self):
        """Suggest system improvements based on learned patterns"""
        try:
            knowledge = getattr(self.learning_agent, 'knowledge_base', {})
            total_patterns = len(knowledge.get('patterns', []))
            self.logger.debug(f'Checking {total_patterns} patterns for improvements')
            if total_patterns > 0:
                self.logger.info(f'System has learned {total_patterns} patterns')
        except Exception as e:
            self.logger.error(f'Error in _suggest_improvements: {str(e)}')
            raise

    def record_outcome(self, success: bool):
        """Record the outcome of a fix attempt"""
        try:
            if success:
                self.metrics['successful_fixes'] += 1
            else:
                self.metrics['failed_fixes'] += 1
            self.metrics['solutions_applied'] += 1
            self.logger.debug(f'Recorded outcome: success={success}')
        except Exception as e:
            self.logger.error(f'Error recording outcome: {str(e)}')
            raise

    def get_metrics(self) -> Dict[str, Any]:
        """Get current evolution metrics"""
        try:
            total = self.metrics['successful_fixes'] + self.metrics['failed_fixes']
            metrics = {**self.metrics, 'uptime_seconds': (datetime.utcnow() - datetime.fromisoformat(self.metrics['start_time'])).total_seconds(), 'success_rate': self.metrics['successful_fixes'] / max(1, total), 'timestamp': datetime.utcnow().isoformat()}
            self.logger.debug(f'Returning metrics: {metrics}')
            return metrics
        except Exception as e:
            self.logger.error(f'Error in get_metrics: {str(e)}')
            return {'error': str(e), 'status': 'error', 'timestamp': datetime.utcnow().isoformat()}
