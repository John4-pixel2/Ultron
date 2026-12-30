"""
Cost Tracking Service for Multi-Model Usage
Tracks token usage and costs per agent and model
"""

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any, Callable
from dataclasses import dataclass, asdict
from collections import defaultdict

logger = logging.getLogger(__name__)


@dataclass
class ModelCostConfig:
    """Cost configuration for a specific model"""
    model_name: str
    input_cost_per_1k: float  # Cost per 1k input tokens
    output_cost_per_1k: float  # Cost per 1k output tokens
    provider: str

@dataclass
class ImageModelCostConfig:
    """Cost configuration for an image generation model"""
    model_name: str
    cost_per_image: float
    resolution: str  # e.g., "1024x1024"
    provider: str


@dataclass
class UsageRecord:
    """Single usage record"""
    timestamp: str
    agent_id: str
    model: str
    input_tokens: int
    output_tokens: int
    total_tokens: int
    cost: float
    task_type: Optional[str] = None
    images_generated: Optional[int] = None
    resolution: Optional[str] = None
    success: bool = True


@dataclass
class AlertConfig:
    """Alert configuration for thresholds"""
    token_threshold: float  # Percentage (0.0-1.0)
    cost_threshold: float  # Maximum cost in USD
    alert_callback: Optional[Callable[[str, Dict[str, Any]], None]] = None


class CostTrackingService:
    """Service for tracking LLM usage and costs with alert system"""
    
    def __init__(self, data_dir: Optional[Path] = None):
        self.data_dir = data_dir or Path(__file__).parent.parent.parent / "data" / "cost_tracking"
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
        self.usage_file = self.data_dir / "usage_records.jsonl"
        self.costs_file = self.data_dir / "costs_summary.json"
        self.config_file = self.data_dir / "model_costs.json"
        
        # Load or create model cost configuration
        self.model_costs, self.image_model_costs = self._load_model_costs()
        
        # In-memory cache for performance
        self.usage_cache: List[UsageRecord] = []
        self.costs_summary: Dict[str, Any] = self._load_costs_summary()
        
        # Alert system
        self.alert_config: Optional[AlertConfig] = None
        self.monthly_token_limit: int = 6000000  # Default: 6M tokens (Groq free tier)
        self.alerts_triggered: List[Dict[str, Any]] = []
        
        # Special model requirements tracking
        self.special_model_requests: List[Dict[str, Any]] = []
    
    def _load_model_costs(self) -> (Dict[str, ModelCostConfig], Dict[str, ImageModelCostConfig]):
        """Load model cost configuration"""
        try:
            if self.config_file.exists():
                with open(self.config_file, 'r') as f:
                    data = json.load(f)
                
                text_costs = {
                    model: ModelCostConfig(**config)
                    for model, config in data.get("text_models", {}).items()
                }
                image_costs = {
                    model: ImageModelCostConfig(**config)
                    for model, config in data.get("image_models", {}).items()
                }
                return text_costs, image_costs
        except Exception as e:
            logger.warning(f"Could not load model costs: {e}")
        
        # Default free model costs (FreeLLMAPI models are free)
        text_defaults, image_defaults = self._get_default_costs()
        return text_defaults, image_defaults
    
    def _get_default_costs(self) -> (Dict[str, ModelCostConfig], Dict[str, ImageModelCostConfig]):
        """Get default cost configuration for FreeLLMAPI models"""
        text_models = {
            "auto": ModelCostConfig("auto", 0.0, 0.0, "freellmapi"),
            "qwen/qwen3-coder:free": ModelCostConfig("qwen/qwen3-coder:free", 0.0, 0.0, "freellmapi"),
            "Qwen/Qwen3-Coder-Next": ModelCostConfig("Qwen/Qwen3-Coder-Next", 0.0, 0.0, "freellmapi"),
            "deepseek-ai/DeepSeek-V4-Flash": ModelCostConfig("deepseek-ai/DeepSeek-V4-Flash", 0.0, 0.0, "freellmapi"),
            "openai/gpt-oss-120b:free": ModelCostConfig("openai/gpt-oss-120b:free", 0.0, 0.0, "freellmapi"),
            # Add fallback costs for non-free models
            "llama-3.3-70b-versatile": ModelCostConfig("llama-3.3-70b-versatile", 0.00059, 0.00079, "groq"),
            "llama-3.1-70b-versatile": ModelCostConfig("llama-3.1-70b-versatile", 0.00059, 0.00079, "groq"),
        }
        image_models = {
            # Example for DALL-E 3 standard quality
            "dall-e-3": ImageModelCostConfig("dall-e-3", 0.040, "1024x1024", "openai")
        }
        return text_models, image_models
    
    def _load_costs_summary(self) -> Dict[str, Any]:
        """Load costs summary from file"""
        try:
            if self.costs_file.exists():
                with open(self.costs_file, 'r') as f:
                    return json.load(f)
        except Exception as e:
            logger.warning(f"Could not load costs summary: {e}")
        
        return {
            "total_cost": 0.0,
            "total_tokens": 0,
            "by_agent": {},
            "by_model": {},
            "by_date": {}
        }
    
    def _save_costs_summary(self):
        """Save costs summary to file"""
        try:
            with open(self.costs_file, 'w') as f:
                json.dump(self.costs_summary, f, indent=2)
        except Exception as e:
            logger.error(f"Could not save costs summary: {e}")
    
    def _append_usage_record(self, record: UsageRecord):
        """Append usage record to file"""
        try:
            with open(self.usage_file, 'a') as f:
                f.write(json.dumps(asdict(record)) + '\n')
        except Exception as e:
            logger.error(f"Could not append usage record: {e}")
    
    def track_usage(self, agent_id: str, model: str, input_tokens: int, 
                   output_tokens: int, task_type: Optional[str] = None, 
                   success: bool = True) -> UsageRecord:
        """Track LLM usage and calculate cost"""
        total_tokens = input_tokens + output_tokens
        
        # Get cost configuration
        cost_config = self.model_costs.get(model, self.model_costs.get("auto"))
        
        # Calculate cost
        input_cost = (input_tokens / 1000) * cost_config.input_cost_per_1k
        output_cost = (output_tokens / 1000) * cost_config.output_cost_per_1k
        total_cost = input_cost + output_cost
        
        # Create usage record
        record = UsageRecord(
            timestamp=datetime.now().isoformat(),
            agent_id=agent_id,
            model=model,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            total_tokens=total_tokens,
            cost=total_cost,
            task_type=task_type,
            success=success
        )
        
        # Update cache
        self.usage_cache.append(record)
        
        # Update summary
        self._update_summary(record)
        
        # Persist to file
        self._append_usage_record(record)
        self._save_costs_summary()
        
        logger.info(f"📊 Tracked usage: {agent_id} with {model} - {total_tokens} tokens, ${total_cost:.6f}")
        
        return record

    def track_image_generation(self, agent_id: str, model: str, images_generated: int, 
                              resolution: str, task_type: Optional[str] = None, 
                              success: bool = True) -> UsageRecord:
        """Track image generation usage and calculate cost"""
        cost_config = self.image_model_costs.get(model)
        if not cost_config:
            logger.error(f"No cost configuration found for image model: {model}")
            return None

        # For simplicity, this example assumes the requested resolution matches the config.
        # A more robust implementation would handle different resolutions.
        total_cost = images_generated * cost_config.cost_per_image

        record = UsageRecord(
            timestamp=datetime.now().isoformat(),
            agent_id=agent_id,
            model=model,
            input_tokens=0, # Not applicable
            output_tokens=0, # Not applicable
            total_tokens=0, # Not applicable
            cost=total_cost,
            task_type=task_type,
            images_generated=images_generated,
            resolution=resolution,
            success=success
        )

        self.usage_cache.append(record)
        self._update_summary(record)
        self._append_usage_record(record)
        self._save_costs_summary()

        logger.info(f"🎨 Tracked image generation: {agent_id} with {model} - {images_generated} image(s), ${total_cost:.6f}")
        return record
    
    def _update_summary(self, record: UsageRecord):
        """Update costs summary with new record"""
        # Update totals
        self.costs_summary["total_cost"] += record.cost
        self.costs_summary["total_tokens"] += record.total_tokens
        
        # Update by agent
        if record.agent_id not in self.costs_summary["by_agent"]:
            self.costs_summary["by_agent"][record.agent_id] = {
                "total_cost": 0.0,
                "total_tokens": 0,
                "usage_count": 0
            }
        
        agent_summary = self.costs_summary["by_agent"][record.agent_id]
        agent_summary["total_cost"] += record.cost
        agent_summary["total_tokens"] += record.total_tokens
        agent_summary["usage_count"] += 1
        
        # Update by model
        if record.model not in self.costs_summary["by_model"]:
            self.costs_summary["by_model"][record.model] = {
                "total_cost": 0.0,
                "total_tokens": 0,
                "usage_count": 0
            }
        
        model_summary = self.costs_summary["by_model"][record.model]
        model_summary["total_cost"] += record.cost
        model_summary["total_tokens"] += record.total_tokens
        model_summary["usage_count"] += 1
        
        # Update by date
        date_key = record.timestamp[:10]  # YYYY-MM-DD
        if date_key not in self.costs_summary["by_date"]:
            self.costs_summary["by_date"][date_key] = {
                "total_cost": 0.0,
                "total_tokens": 0,
                "usage_count": 0
            }
        
        date_summary = self.costs_summary["by_date"][date_key]
        date_summary["total_cost"] += record.cost
        date_summary["total_tokens"] += record.total_tokens
        date_summary["usage_count"] += 1
        
        # Check for alerts after updating summary
        self._check_alerts(record)
    
    def configure_alerts(self, token_threshold: float = 0.8, cost_threshold: float = 10.0,
                        alert_callback: Optional[Callable[[str, Dict[str, Any]], None]] = None):
        """Configure alert thresholds and callback"""
        self.alert_config = AlertConfig(
            token_threshold=token_threshold,
            cost_threshold=cost_threshold,
            alert_callback=alert_callback
        )
        logger.info(f"🚨 Alerts configured: token_threshold={token_threshold:.0%}, cost_threshold=${cost_threshold:.2f}")
    
    def set_monthly_token_limit(self, limit: int):
        """Set monthly token limit for alerts"""
        self.monthly_token_limit = limit
        logger.info(f"📊 Monthly token limit set to {limit:,} tokens")
    
    def _check_alerts(self, record: UsageRecord):
        """Check if thresholds are exceeded and trigger alerts"""
        if not self.alert_config:
            return
        
        # Get current month's usage
        current_month = datetime.now().strftime("%Y-%m")
        monthly_usage = self.costs_summary["by_date"].get(current_month, {"total_tokens": 0, "total_cost": 0.0})
        
        # Check token threshold
        token_usage_ratio = monthly_usage["total_tokens"] / self.monthly_token_limit
        if token_usage_ratio >= self.alert_config.token_threshold:
            alert_msg = f"🚨 CRITICAL: Token usage at {token_usage_ratio:.1%} of monthly limit ({monthly_usage['total_tokens']:,}/{self.monthly_token_limit:,})"
            alert_data = {
                "type": "token_threshold",
                "severity": "critical" if token_usage_ratio >= 0.9 else "warning",
                "usage_ratio": token_usage_ratio,
                "used_tokens": monthly_usage["total_tokens"],
                "limit": self.monthly_token_limit,
                "timestamp": datetime.now().isoformat()
            }
            self._trigger_alert(alert_msg, alert_data)
        
        # Check cost threshold
        if monthly_usage["total_cost"] >= self.alert_config.cost_threshold:
            alert_msg = f"💰 COST ALERT: Monthly cost ${monthly_usage['total_cost']:.2f} exceeds threshold ${self.alert_config.cost_threshold:.2f}"
            alert_data = {
                "type": "cost_threshold",
                "severity": "warning",
                "current_cost": monthly_usage["total_cost"],
                "threshold": self.alert_config.cost_threshold,
                "timestamp": datetime.now().isoformat()
            }
            self._trigger_alert(alert_msg, alert_data)
    
    def _trigger_alert(self, message: str, alert_data: Dict[str, Any]):
        """Trigger alert via callback and log"""
        # Log the alert
        logger.warning(message)
        
        # Store alert in history
        self.alerts_triggered.append(alert_data)
        
        # Call custom callback if configured
        if self.alert_config and self.alert_config.alert_callback:
            try:
                self.alert_config.alert_callback(message, alert_data)
            except Exception as e:
                logger.error(f"Alert callback failed: {e}")
    
    def request_special_model(self, model: str, reason: str, priority: str = "medium"):
        """Request special model for specific task"""
        request = {
            "timestamp": datetime.now().isoformat(),
            "model": model,
            "reason": reason,
            "priority": priority,
            "status": "pending"
        }
        self.special_model_requests.append(request)
        
        logger.warning(f"🎯 SPECIAL MODEL REQUEST: {model} for '{reason}' (priority: {priority})")
        
        # Trigger alert if callback configured
        if self.alert_config and self.alert_config.alert_callback:
            alert_msg = f"🎯 Special model requested: {model} - {reason}"
            self.alert_config.alert_callback(alert_msg, request)
        
        return request
    
    def get_agent_costs(self, agent_id: str) -> Dict[str, Any]:
        """Get cost summary for specific agent"""
        return self.costs_summary["by_agent"].get(agent_id, {
            "total_cost": 0.0,
            "total_tokens": 0,
            "usage_count": 0
        })
    
    def get_model_costs(self, model: str) -> Dict[str, Any]:
        """Get cost summary for specific model"""
        return self.costs_summary["by_model"].get(model, {
            "total_cost": 0.0,
            "total_tokens": 0,
            "usage_count": 0
        })
    
    def get_total_costs(self) -> Dict[str, Any]:
        """Get total cost summary"""
        return self.costs_summary
    
    def get_most_expensive_models(self, limit: int = 5) -> List[Dict[str, Any]]:
        """Get most expensive models by total cost"""
        models = [
            {"model": model, **summary}
            for model, summary in self.costs_summary["by_model"].items()
        ]
        models.sort(key=lambda x: x["total_cost"], reverse=True)
        return models[:limit]
    
    def get_most_active_agents(self, limit: int = 5) -> List[Dict[str, Any]]:
        """Get most active agents by usage count"""
        agents = [
            {"agent_id": agent_id, **summary}
            for agent_id, summary in self.costs_summary["by_agent"].items()
        ]
        agents.sort(key=lambda x: x["usage_count"], reverse=True)
        return agents[:limit]
    
    def export_report(self, output_file: Optional[Path] = None) -> str:
        """Export cost tracking report"""
        if output_file is None:
            output_file = self.data_dir / f"cost_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        report = {
            "generated_at": datetime.now().isoformat(),
            "summary": self.costs_summary,
            "most_expensive_models": self.get_most_expensive_models(),
            "most_active_agents": self.get_most_active_agents(),
            "alerts_triggered": self.alerts_triggered,
            "special_model_requests": self.special_model_requests,
            "monthly_token_limit": self.monthly_token_limit
        }
        
        with open(output_file, 'w') as f:
            json.dump(report, f, indent=2)
        
        logger.info(f"📄 Cost report exported to {output_file}")
        return str(output_file)
    
    def get_alerts(self) -> List[Dict[str, Any]]:
        """Get all triggered alerts"""
        return self.alerts_triggered
    
    def get_special_model_requests(self) -> List[Dict[str, Any]]:
        """Get all special model requests"""
        return self.special_model_requests
    
    def get_current_month_usage(self) -> Dict[str, Any]:
        """Get current month's usage statistics"""
        current_month = datetime.now().strftime("%Y-%m")
        monthly_usage = self.costs_summary["by_date"].get(current_month, {"total_tokens": 0, "total_cost": 0.0, "usage_count": 0})
        
        token_usage_ratio = monthly_usage["total_tokens"] / self.monthly_token_limit if self.monthly_token_limit > 0 else 0
        
        return {
            "month": current_month,
            "total_tokens": monthly_usage["total_tokens"],
            "total_cost": monthly_usage["total_cost"],
            "usage_count": monthly_usage["usage_count"],
            "token_limit": self.monthly_token_limit,
            "usage_ratio": token_usage_ratio,
            "remaining_tokens": max(0, self.monthly_token_limit - monthly_usage["total_tokens"]),
            "status": "critical" if token_usage_ratio >= 0.9 else "warning" if token_usage_ratio >= 0.8 else "ok"
        }


# Global instance
_cost_tracking_service: Optional[CostTrackingService] = None


def get_cost_tracking_service() -> CostTrackingService:
    """Get global cost tracking service instance"""
    global _cost_tracking_service
    if _cost_tracking_service is None:
        _cost_tracking_service = CostTrackingService()
    return _cost_tracking_service
