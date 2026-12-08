from src.observability import setup_observability


def main():

    # 1. Get input from the user
    try:
        number = int(input("Enter the number: "))
        percentage = int(input("Enter the percentage: "))

    except ValueError:
        print("Please enter valid whole numbers.")
        return

    # 2. Initialize Langfuse and instrumentation
    langfuse = setup_observability()

    # Import application components after instrumentation setup
    from crewai import Crew, Process

    from src.agents import calculator, explainer
    from src.tasks import create_tasks
    from src.custom_functions import prepare_problem

    try:

        # 3. Create a parent observation
        with langfuse.start_as_current_observation(
            as_type="span",
            name="Math Assistant"
        ) as app_span:

            # 4. Execute our custom Python function
            problem = prepare_problem(number, percentage)

            print("\nProblem:", problem)

            # 5. Create tasks
            tasks = create_tasks(problem)

            # 6. Create the Crew
            crew = Crew(
                agents=[calculator, explainer],
                tasks=tasks,
                process=Process.sequential,
                verbose=True
            )

            # 7. Execute the Crew
            result = crew.kickoff()

            print("\nFinal Answer:")
            print(result)

            # 8. Update parent observation
            app_span.update(
                input={
                    "number": number,
                    "percentage": percentage
                },
                output=str(result)
            )

    finally:

        # 9. Send pending observations to Langfuse
        langfuse.flush()


if __name__ == "__main__":
    main()
