"""
Goal Management System

This module provides the tools to define, parse, and manage goals for the AI system.
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List


@dataclass
class Goal:
    """
    Represents a single goal for the AI system.
    """

    id: str
    description: str
    priority: int = 10
    dependencies: List[str] = field(default_factory=list)
    completed: bool = False


class GoalManager:
    """
    Parses and manages goals from a goal definition file.
    """

    def __init__(self, goal_file: str):
        self.goal_file = goal_file
        self.goals: Dict[str, Goal] = {}

    def load_goals(self):
        """
        Loads and parses goals from the goal definition file.
        """
        try:
            with open(self.goal_file, "r") as f:
                content = f.read()
            goal_blocks = content.strip().split("---")
            for i, block in enumerate(goal_blocks):
                if not block.strip():
                    continue
                lines = block.strip().split("\n")
                goal_data = {}
                for line in lines:
                    if ":" in line:
                        key, value = line.split(":", 1)
                        goal_data[key.strip()] = value.strip()
                if "id" not in goal_data:
                    print(
                        f"Warning: Goal block {i + 1} is missing an 'id' and will be skipped."
                    )
                    continue
                try:
                    priority = int(goal_data.get("priority", 10))
                except ValueError:
                    print(
                        f"Warning: Invalid priority for goal '{goal_data['id']}'. Using default priority 10."
                    )
                    priority = 10
                goal = Goal(
                    id=goal_data["id"],
                    description=goal_data.get("description", ""),
                    priority=priority,
                    dependencies=[
                        dep.strip()
                        for dep in goal_data.get("dependencies", "").split(",")
                        if dep.strip()
                    ],
                )
                self.goals[goal.id] = goal
        except FileNotFoundError:
            print(f"Warning: Goal file not found at {self.goal_file}")
        except Exception as e:
            print(f"Error loading goals: {e}")

    def get_goal(self, goal_id: str) -> Goal:
        """
        Retrieves a goal by its ID.
        """
        return self.goals.get(goal_id)

    def get_all_goals(self) -> List[Goal]:
        """
        Returns a list of all loaded goals.
        """
        return list(self.goals.values())

    def update_goal_status(self, goal_id: str, completed: bool):
        """
        Updates the completion status of a goal.
        """
        if goal_id in self.goals:
            self.goals[goal_id].completed = completed
        else:
            print(f"Warning: Goal with id '{goal_id}' not found.")

    def get_actionable_goals(self) -> List[Goal]:
        """
        Returns a list of goals that are not completed and whose dependencies are met.
        """
        actionable = []
        for goal in self.goals.values():
            if not goal.completed:
                dependencies_met = all(
                    (
                        self.goals.get(dep_id) and self.goals.get(dep_id).completed
                        for dep_id in goal.dependencies
                    )
                )
                if dependencies_met:
                    actionable.append(goal)
        return sorted(actionable, key=lambda g: g.priority)


if __name__ == "__main__":
    with open("goals.txt", "w") as f:
        f.write(
            "\nid: foundation\ndescription: Build the core infrastructure\npriority: 1\n---\nid: testing\ndescription: Implement a comprehensive testing suite\npriority: 2\ndependencies: foundation\n---\nid: self-healing\ndescription: Implement a self-healing system\npriority: 3\ndependencies: testing\n---\n# This goal is missing an id and should be skipped\ndescription: This is a goal without an id\npriority: 4\n---\nid: invalid-priority\ndescription: This goal has an invalid priority\npriority: high\n"
        )
    goal_manager = GoalManager("goals.txt")
    goal_manager.load_goals()
    print("--- Initial Actionable Goals ---")
    actionable_goals = goal_manager.get_actionable_goals()
    for goal in actionable_goals:
        print(f"- {goal.id}: {goal.description}")
    print("\n--- Completing 'foundation' Goal ---")
    goal_manager.update_goal_status("foundation", True)
    print("\n--- New Actionable Goals ---")
    actionable_goals = goal_manager.get_actionable_goals()
    for goal in actionable_goals:
        print(f"- {goal.id}: {goal.description}")
