from crewai import Task
from src.agents import calculator, explainer


def create_tasks(problem: str):

    # Task 1: Calculate
    calculation_task = Task(
        name="Calculation Task",
        description=f"""
        Solve this mathematical problem:

        {problem}

        Show the calculation steps clearly.
        """,
        expected_output="""
        The numerical answer with clear calculation steps.
        """,
        agent=calculator
    )

    # Task 2: Explain
    explanation_task = Task(
        name="Explanation Task",
        description="""
        Explain the calculation performed in the previous task.

        Use the previous task's output.
        Explain each step in simple language.
        """,
        expected_output="""
        A beginner-friendly explanation of the calculation.
        """,
        agent=explainer,
        context=[calculation_task]
    )

    return [calculation_task, explanation_task]
