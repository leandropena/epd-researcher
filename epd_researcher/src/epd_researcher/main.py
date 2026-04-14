#!/usr/bin/env python
import sys
import warnings

from datetime import datetime

from epd_researcher.crew import EpdResearcher

warnings.filterwarnings("ignore", category=SyntaxWarning, module="pysbd")

# This main file is intended to be a way for you to run your
# crew locally, so refrain from adding unnecessary logic into this file.
# Replace with inputs you want to test with, it will automatically
# interpolate any tasks and agents information

def run():
    """
    Run the crew.
    """
    inputs = {
        "presentation_scope": "EPD mocked integration demo",
        "target_board_reference": "https://miro.com/app/board/uXjVGmGIQkE=/",
        "target_frame_title": "EPD-Docs",
        "source_files": ", ".join(
            [
                "crewai/crew-test/epd-researcher/epd_researcher/knowledge/salesforce_opportunity.json",
                "crewai/crew-test/epd-researcher/epd_researcher/knowledge/sentiment_analysis.txt",
                "crewai/crew-test/epd-researcher/epd_researcher/knowledge/snowflake_kpi_q3.md",
            ]
        ),
        "current_year": str(datetime.now().year),
    }

    try:
        EpdResearcher().crew().kickoff(inputs=inputs)
    except Exception as e:
        raise Exception(f"An error occurred while running the crew: {e}")


def train():
    """
    Train the crew for a given number of iterations.
    """
    inputs = {
        "presentation_scope": "EPD mocked integration demo",
        "target_board_reference": "https://miro.com/app/board/uXjVGmGIQkE=/",
        "target_frame_title": "EPD-Docs",
        "source_files": ", ".join(
            [
                "crewai/crew-test/epd-researcher/epd_researcher/knowledge/salesforce_opportunity.json",
                "crewai/crew-test/epd-researcher/epd_researcher/knowledge/sentiment_analysis.txt",
                "crewai/crew-test/epd-researcher/epd_researcher/knowledge/snowflake_kpi_q3.md",
            ]
        ),
        "current_year": str(datetime.now().year),
    }
    try:
        EpdResearcher().crew().train(n_iterations=int(sys.argv[1]), filename=sys.argv[2], inputs=inputs)

    except Exception as e:
        raise Exception(f"An error occurred while training the crew: {e}")

def replay():
    """
    Replay the crew execution from a specific task.
    """
    try:
        EpdResearcher().crew().replay(task_id=sys.argv[1])

    except Exception as e:
        raise Exception(f"An error occurred while replaying the crew: {e}")

def test():
    """
    Test the crew execution and returns the results.
    """
    inputs = {
        "presentation_scope": "EPD mocked integration demo",
        "target_board_reference": "https://miro.com/app/board/uXjVGmGIQkE=/",
        "target_frame_title": "EPD-Docs",
        "source_files": ", ".join(
            [
                "crewai/crew-test/epd-researcher/epd_researcher/knowledge/salesforce_opportunity.json",
                "crewai/crew-test/epd-researcher/epd_researcher/knowledge/sentiment_analysis.txt",
                "crewai/crew-test/epd-researcher/epd_researcher/knowledge/snowflake_kpi_q3.md",
            ]
        ),
        "current_year": str(datetime.now().year),
    }

    try:
        EpdResearcher().crew().test(n_iterations=int(sys.argv[1]), eval_llm=sys.argv[2], inputs=inputs)

    except Exception as e:
        raise Exception(f"An error occurred while testing the crew: {e}")

def run_with_trigger():
    """
    Run the crew with trigger payload.
    """
    import json

    if len(sys.argv) < 2:
        raise Exception("No trigger payload provided. Please provide JSON payload as argument.")

    try:
        trigger_payload = json.loads(sys.argv[1])
    except json.JSONDecodeError:
        raise Exception("Invalid JSON payload provided as argument")

    inputs = {
        "crewai_trigger_payload": trigger_payload,
        "presentation_scope": trigger_payload.get("presentation_scope", "EPD mocked integration demo"),
        "target_board_reference": trigger_payload.get("target_board_reference", ""),
        "target_frame_title": trigger_payload.get("target_frame_title", "EPD-Docs"),
        "source_files": trigger_payload.get("source_files", ""),
        "current_year": str(datetime.now().year),
    }

    try:
        result = EpdResearcher().crew().kickoff(inputs=inputs)
        return result
    except Exception as e:
        raise Exception(f"An error occurred while running the crew with trigger: {e}")
