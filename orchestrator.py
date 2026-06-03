"""
agents/orchestrator.py
----------------------
Multi-agent orchestrator for the Databricks pipeline TDD workflow.

Agent Map
---------
SpecAgent     → parse requirement, emit PipelineSpec
TestAgent     → generate pytest stubs from PipelineSpec  (Red)
ImplAgent     → generate minimum implementation          (Green)
RefactorAgent → apply OOP patterns                       (Refactor)
BundleAgent   → generate / validate databricks.yml
CIAgent       → generate GitHub Actions workflow

Usage (Copilot: invoke with #agent:<AgentName> comment)
-------------------------------------------------------
  # #agent:SpecAgent   "Ingest raw CSV from ADLS and validate schema"
  # #agent:TestAgent   spec=revenue_spec
  # #agent:ImplAgent   failing_tests=tests/unit/test_ingest.py
  # #agent:RefactorAgent  green_impl=src/pipeline/ingest.py
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum, auto
from pathlib import Path
from typing import Protocol


# ---------------------------------------------------------------------------
# Domain models
# ---------------------------------------------------------------------------

class AgentRole(Enum):
    SPEC     = auto()
    TEST     = auto()
    IMPL     = auto()
    REFACTOR = auto()
    BUNDLE   = auto()
    CI       = auto()


@dataclass
class PipelineSpec:
    """Output of SpecAgent — consumed by TestAgent."""
    name: str
    description: str
    inputs: list[str]          # Unity Catalog table paths
    outputs: list[str]         # Unity Catalog table paths
    business_rules: list[str]  # human-readable invariants
    error_cases: list[str]     # conditions that must raise


@dataclass
class AgentTask:
    role: AgentRole
    spec: PipelineSpec
    artifacts: dict[str, Path] = field(default_factory=dict)


# ---------------------------------------------------------------------------
# Agent Protocol — each concrete agent must implement this
# ---------------------------------------------------------------------------

class Agent(Protocol):
    role: AgentRole

    def run(self, task: AgentTask) -> AgentTask:
        """Execute the agent's responsibility and return updated task."""
        ...


# ---------------------------------------------------------------------------
# Orchestrator
# ---------------------------------------------------------------------------

class PipelineOrchestrator:
    """
    Routes AgentTasks through the TDD cycle.
    Dependency-injected agents make this fully testable.
    """

    # TDD cycle order is enforced here
    _CYCLE: list[AgentRole] = [
        AgentRole.SPEC,
        AgentRole.TEST,
        AgentRole.IMPL,
        AgentRole.REFACTOR,
        AgentRole.BUNDLE,
        AgentRole.CI,
    ]

    def __init__(self, agents: dict[AgentRole, Agent]) -> None:
        self._agents = agents

    def run_full_cycle(self, spec: PipelineSpec) -> AgentTask:
        """Execute all agents in TDD order."""
        task = AgentTask(role=AgentRole.SPEC, spec=spec)
        for role in self._CYCLE:
            agent = self._agents.get(role)
            if agent is None:
                raise ValueError(f"No agent registered for role: {role}")
            task = agent.run(task)
        return task

    def run_from(self, role: AgentRole, task: AgentTask) -> AgentTask:
        """Resume cycle from a specific agent (e.g. after manual Red check)."""
        start = self._CYCLE.index(role)
        for r in self._CYCLE[start:]:
            task = self._agents[r].run(task)
        return task
