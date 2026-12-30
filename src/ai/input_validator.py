"""
Input Validator Module

This module provides reusable components for validating input data
using Pydantic models. It forms the core of the Validation Agent's capability.
It is intentionally kept separate from any specific agent framework like AutoGen
to be universally usable.
"""

from typing import Any, Dict

from pydantic import BaseModel, Field, ValidationError


class MissionParameters(BaseModel):
    """
    Defines the data structure for a valid mission input. This acts as a
    strict contract for any mission the Supervisor is asked to perform.
    """

    objective: str = Field(
        ..., min_length=10, description="A clear, specific objective for the mission."
    )
    target_files: list[str] = Field(
        default=[], description="A list of relevant files for the mission."
    )
    priority: str = Field(
        default="Medium",
        description="The mission priority, must be one of Low, Medium, or High.",
        pattern="^(Low|Medium|High)$",
    )


def validate_mission_params(params: Dict[str, Any]) -> MissionParameters:
    """
    Checks if the input dictionary is valid against the MissionParameters model.
    Returns a validated MissionParameters object on success.
    Raises a pydantic.ValidationError on failure, which must be caught by the caller.
    """
    return MissionParameters(**params)
