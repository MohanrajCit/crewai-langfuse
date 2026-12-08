from langfuse import observe


@observe()
def prepare_problem(number: int, percentage: int) -> str:

    problem = f"Calculate {percentage}% of {number}."

    return problem
