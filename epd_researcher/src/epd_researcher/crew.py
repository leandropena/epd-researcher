from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, after_kickoff, agent, before_kickoff, crew, task
from crewai.agents.agent_builder.base_agent import BaseAgent
from epd_researcher.tools.miro_publish_tools import (
    run_publish_mock_docs_to_miro,
)
# If you want to run a snippet of code before or after the crew starts,
# you can use the @before_kickoff and @after_kickoff decorators
# https://docs.crewai.com/concepts/crews#example-crew-class-with-decorators

@CrewBase
class EpdResearcher():
    """EpdResearcher crew"""

    agents: list[BaseAgent]
    tasks: list[Task]
    kickoff_inputs: dict

    # Learn more about YAML configuration files here:
    # Agents: https://docs.crewai.com/concepts/agents#yaml-configuration-recommended
    # Tasks: https://docs.crewai.com/concepts/tasks#yaml-configuration-recommended
    
    # If you would like to add tools to your agents, you can learn more about it here:
    # https://docs.crewai.com/concepts/agents#agent-tools
    @before_kickoff
    def capture_kickoff_inputs(self, inputs):
        self.kickoff_inputs = inputs
        return inputs

    @after_kickoff
    def enforce_live_publish_execution(self, result):
        """
        Ensure a real Miro publish attempt is executed after planning tasks.
        This prevents false-positive 'success' reports from LLM-only outputs.
        """
        board_reference = self.kickoff_inputs.get("target_board_reference", "")
        frame_title = self.kickoff_inputs.get("target_frame_title", "")
        source_files_csv = self.kickoff_inputs.get("source_files", "")

        live_report = run_publish_mock_docs_to_miro(
            board_reference=board_reference,
            frame_title=frame_title,
            source_files_csv=source_files_csv,
        )

        with open("publish_execution_result.json", "w", encoding="utf-8") as f:
            import json
            f.write(json.dumps(live_report, indent=2))

        return result

    @agent
    def miro_context_resolver(self) -> Agent:
        return Agent(
            config=self.agents_config['miro_context_resolver'], # type: ignore[index]
            verbose=True
        )

    @agent
    def mock_data_transformer(self) -> Agent:
        return Agent(
            config=self.agents_config['mock_data_transformer'], # type: ignore[index]
            verbose=True
        )

    @agent
    def miro_publish_planner(self) -> Agent:
        return Agent(
            config=self.agents_config['miro_publish_planner'], # type: ignore[index]
            verbose=True
        )

    # To learn more about structured task outputs,
    # task dependencies, and task callbacks, check out the documentation:
    # https://docs.crewai.com/concepts/tasks#overview-of-a-task
    @task
    def resolve_live_miro_context_task(self) -> Task:
        return Task(
            config=self.tasks_config['resolve_live_miro_context_task'], # type: ignore[index]
            output_file='context_runbook.md'
        )

    @task
    def transform_mock_sources_task(self) -> Task:
        return Task(
            config=self.tasks_config['transform_mock_sources_task'], # type: ignore[index]
            context=[self.resolve_live_miro_context_task()],
            output_file='mock_docs_package.md'
        )

    @task
    def build_publish_payload_task(self) -> Task:
        return Task(
            config=self.tasks_config['build_publish_payload_task'], # type: ignore[index]
            context=[
                self.resolve_live_miro_context_task(),
                self.transform_mock_sources_task()
            ],
            output_file='publish_payloads.md'
        )

    @crew
    def crew(self) -> Crew:
        """Creates the EpdResearcher crew"""
        # To learn how to add knowledge sources to your crew, check out the documentation:
        # https://docs.crewai.com/concepts/knowledge#what-is-knowledge

        return Crew(
            agents=self.agents, # Automatically created by the @agent decorator
            tasks=self.tasks, # Automatically created by the @task decorator
            process=Process.sequential,
            verbose=True,
            # process=Process.hierarchical, # In case you wanna use that instead https://docs.crewai.com/how-to/Hierarchical/
        )
