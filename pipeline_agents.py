"""
agents/pipeline_agents.py
--------------------------
Concrete agent implementations.
Each agent has ONE responsibility (SRP).

Copilot usage: open this file and use #agent:<Role> comments
to instruct Copilot which agent persona to adopt.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from pyspark.sql import DataFrame, SparkSession

from src.agents.orchestrator import Agent, AgentRole, AgentTask, PipelineSpec


# ---------------------------------------------------------------------------
# SpecAgent — translates requirements to PipelineSpec
# ---------------------------------------------------------------------------
# #agent:SpecAgent
# Requirement: "Ingest raw sales CSV from ADLS, validate schema, write to
#               Bronze Delta table in Unity Catalog"
# → emit PipelineSpec with inputs, outputs, business_rules, error_cases

class SpecAgent:
    role = AgentRole.SPEC

    def run(self, task: AgentTask) -> AgentTask:
        # Copilot: populate spec.business_rules and spec.error_cases
        # from task.spec.description using domain knowledge
        return task


# ---------------------------------------------------------------------------
# TestAgent — writes pytest stubs (TDD Red phase)
# ---------------------------------------------------------------------------
# #agent:TestAgent spec=task.spec
# → generate tests/unit/test_<spec.name>.py
# → MUST fail before ImplAgent is called

class TestAgent:
    role = AgentRole.TEST

    def run(self, task: AgentTask) -> AgentTask:
        # Copilot: generate pytest file at tests/unit/test_{spec.name}.py
        # Rules: AAA pattern, chispa, fixture for SparkSession, no impl
        output_path = Path(f"tests/unit/test_{task.spec.name}.py")
        task.artifacts["test_file"] = output_path
        return task


# ---------------------------------------------------------------------------
# ImplAgent — minimum implementation (TDD Green phase)
# ---------------------------------------------------------------------------
# #agent:ImplAgent failing_tests=task.artifacts["test_file"]
# → generate src/pipeline/<spec.name>.py
# → ONLY enough to pass tests — no extra features

class ImplAgent:
    role = AgentRole.IMPL

    def __init__(self, spark: SparkSession) -> None:
        self._spark = spark          # DI — never getOrCreate() here

    def run(self, task: AgentTask) -> AgentTask:
        # Copilot: read test file, generate minimum implementation
        output_path = Path(f"src/pipeline/{task.spec.name}.py")
        task.artifacts["impl_file"] = output_path
        return task


# ---------------------------------------------------------------------------
# RefactorAgent — OOP refactor (TDD Refactor phase)
# ---------------------------------------------------------------------------
# #agent:RefactorAgent green_impl=task.artifacts["impl_file"]
# Apply: SRP · DI · dataclass config · verb_noun methods
# Constraint: ALL tests must stay green

class RefactorAgent:
    role = AgentRole.REFACTOR

    def run(self, task: AgentTask) -> AgentTask:
        # Copilot: refactor impl_file using OOP patterns
        # Do NOT touch any test files
        return task


# ---------------------------------------------------------------------------
# BundleAgent — generates databricks.yml
# ---------------------------------------------------------------------------
# #agent:BundleAgent spec=task.spec env=dev|staging|prod

class BundleAgent:
    role = AgentRole.BUNDLE

    def run(self, task: AgentTask) -> AgentTask:
        # Copilot: generate bundle/databricks.yml for task.spec
        bundle_path = Path("bundle/databricks.yml")
        task.artifacts["bundle_file"] = bundle_path
        return task


# ---------------------------------------------------------------------------
# CIAgent — generates GitHub Actions workflow
# ---------------------------------------------------------------------------
# #agent:CIAgent triggers=[push,pull_request] envs=[dev,staging,prod]

class CIAgent:
    role = AgentRole.CI

    def run(self, task: AgentTask) -> AgentTask:
        # Copilot: generate .github/workflows/ci.yml
        # Rules: pytest on PR, bundle deploy only on main merge
        ci_path = Path(".github/workflows/ci.yml")
        task.artifacts["ci_file"] = ci_path
        return task
