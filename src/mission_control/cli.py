"""
Mission Control CLI

Command-line interface for interacting with the mission control system.
"""
import json
from datetime import datetime
from pathlib import Path
from typing import List, Optional

import typer

from . import Goal, GoalStatus, MissionControl, Priority, get_mission_control
from core.agent_router import AgentRouter, route_task

app = typer.Typer(help='Mission Control System CLI')
mc = get_mission_control()

@app.command()
def status():
    """Show mission status."""
    typer.echo('\n' + '🚀 Mission Control Status'.center(50, '=') + '\n')
    typer.echo(mc.generate_report())

@app.command()
def list_goals(status: Optional[str]=typer.Option(None, '--status', '-s', help='Filter by status (not_started, in_progress, completed, failed, blocked)'), priority: Optional[str]=typer.Option(None, '--priority', '-p', help='Filter by priority (critical, high, medium, low)')):
    """List all goals with optional filtering."""
    goals = list(mc.goals.values())
    if status:
        status_enum = GoalStatus(status.lower())
        goals = [g for g in goals if g.status == status_enum]
    if priority:
        priority_enum = Priority[priority.upper()]
        goals = [g for g in goals if g.priority == priority_enum]
    if not goals:
        typer.echo('No goals found matching the criteria.')
        return
    for goal in goals:
        status = mc.get_goal_status(goal.id)
        blocked = ' 🔒' if status['is_blocked'] else ''
        typer.echo(f"\n{goal.title} [{goal.id}]{blocked}\n  Status: {goal.status.value}\n  Priority: {goal.priority.name}\n  Progress: {'█' * int(goal.progress * 20):20} {goal.progress * 100:.0f}%\n  Updated: {goal.updated_at.strftime('%Y-%m-%d %H:%M')}\n  {goal.description}")
        if status['blocked_by']:
            deps = ', '.join(status['blocked_by'])
            typer.echo(f'  \n  Blocked by: {deps}')

@app.command()
def add_goal(title: str=typer.Argument(..., help='Goal title'), description: str=typer.Argument(..., help='Goal description'), priority: str=typer.Option('medium', '--priority', '-p', help='Priority (critical, high, medium, low)'), depends_on: List[str]=typer.Option([], '--depends-on', '-d', help='Goal IDs this goal depends on')):
    """Add a new goal."""
    try:
        goal_id = ''.join((c if c.isalnum() else '_' for c in title.lower().replace(' ', '_')))
        goal = Goal(id=goal_id, title=title, description=description, priority=Priority[priority.upper()], depends_on=depends_on)
        mc.add_goal(goal)
        typer.echo(f'✅ Added new goal: {title} [{goal_id}]')
    except Exception as e:
        typer.echo(f'❌ Error: {str(e)}', err=True)
        raise typer.Exit(1)

@app.command()
def update_progress(goal_id: str=typer.Argument(..., help='Goal ID'), progress: float=typer.Argument(..., help='Progress (0.0 to 1.0)', min=0.0, max=1.0)):
    """Update goal progress."""
    try:
        mc.update_goal_progress(goal_id, progress)
        goal = mc.goals[goal_id]
        typer.echo(f'✅ Updated {goal.title}: {progress * 100:.0f}% complete\n   New status: {goal.status.value}')
    except KeyError:
        typer.echo(f'❌ Error: Goal {goal_id} not found', err=True)
        raise typer.Exit(1)
    except Exception as e:
        typer.echo(f'❌ Error: {str(e)}', err=True)
        raise typer.Exit(1)

@app.command()
def show_goal(goal_id: str):
    """Show detailed information about a goal."""
    goal = mc.goals.get(goal_id)
    if not goal:
        typer.echo(f'Goal {goal_id} not found', err=True)
        raise typer.Exit(1)
    status = mc.get_goal_status(goal_id)
    typer.echo(f'\n{goal.title.upper()}\n' + '=' * len(goal.title))
    typer.echo(f'ID:          {goal.id}')
    typer.echo(f'Status:      {goal.status.value}')
    typer.echo(f'Priority:    {goal.priority.name}')
    typer.echo(f'Progress:    {goal.progress * 100:.0f}%')
    typer.echo(f"Created:     {goal.created_at.strftime('%Y-%m-%d %H:%M')}")
    typer.echo(f"Last Update: {goal.updated_at.strftime('%Y-%m-%d %H:%M')}")
    if status['blocked_by']:
        typer.echo('\n🔴 BLOCKED BY:')
        for dep_id in status['blocked_by']:
            dep = mc.goals[dep_id]
            typer.echo(f'- {dep.title} [{dep_id}] ({dep.status.value})')
    if goal.depends_on:
        typer.echo('\n📋 DEPENDENCIES:')
        for dep_id in goal.depends_on:
            dep = mc.goals[dep_id]
            status = '✅' if dep.status == GoalStatus.COMPLETED else '❌'
            typer.echo(f'{status} {dep.title} [{dep_id}] ({dep.status.value})')
    if goal.metrics:
        typer.echo('\n📊 METRICS:')
        for key, value in goal.metrics.items():
            typer.echo(f'- {key}: {value}')
    typer.echo(f'\n📝 DESCRIPTION:\n{goal.description}')

@app.command()
def route(
    input_text: str = typer.Argument(..., help='Input to classify and route'),
    workflow: Optional[str] = typer.Option(None, '--workflow', '-w', help='Workflow file context'),
    task: str = typer.Option('optimize', '--task', '-t', help='Task type'),
    auto_execute: bool = typer.Option(False, '--auto-execute', '-a', help='Auto-execute low-risk tasks'),
    approve: bool = typer.Option(False, '--approve', help='Approve medium/high risk tasks'),
):
    """Route input to appropriate specialist agent."""
    typer.echo(f'\n🧭 Agent Router: Processing input')
    typer.echo(f'   Input: {input_text}')
    
    context = {"task": task}
    if workflow:
        context["workflow"] = workflow
    
    # Route
    result = route_task(input_text, context, auto_execute=auto_execute)
    
    typer.echo(f'\n📊 Routing Result:')
    typer.echo(f'   Agent: {result.agent_name}')
    typer.echo(f'   Confidence: {result.confidence:.0%}')
    typer.echo(f'   Risk Level: {result.risk_level.value}')
    typer.echo(f'   Requires Approval: {result.requires_approval}')
    
    # Execute if approved or auto-executed
    if result.context.get("auto_executed"):
        typer.echo(f'\n✅ Auto-executed (low risk)')
    elif result.requires_approval:
        if approve:
            typer.echo(f'\n🚀 Executing with approval...')
            execution = result.agent_instance.optimize_workflow(
                workflow, auto_apply=False
            ) if hasattr(result.agent_instance, 'optimize_workflow') else {"success": False}
            
            if execution.get("success"):
                typer.echo(f'✅ Execution successful')
                typer.echo(f'   Applied: {execution.get("applied_changes", [])}')
                typer.echo(f'   Pending: {execution.get("needs_approval", 0)} suggestions need review')
            else:
                typer.echo(f'❌ Execution failed: {execution.get("error", "Unknown")}')
        else:
            typer.echo(f'\n⏸️  Paused - requires approval (--approve to execute)')
    
    typer.echo()

if __name__ == '__main__':
    app()
