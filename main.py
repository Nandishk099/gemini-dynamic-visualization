
import json
import math
import os

import matplotlib.pyplot as plt
from dotenv import load_dotenv
from google import genai


# --------------------------------------------------
# 1. ENVIRONMENT CONFIGURATION
# --------------------------------------------------

load_dotenv()

GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")


def get_gemini_client():
    """
    Create the Gemini client only when an API call is required.
    This allows other functions to be imported and tested
    without configuring an API key.
    """

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError(
            "GEMINI_API_KEY is missing. "
            "Please configure it in your .env file."
        )

    return genai.Client(api_key=api_key)


# --------------------------------------------------
# 2. SAMPLE DATA
# --------------------------------------------------

SAMPLE_DATA = [
    {"service": "Cloud Functions", "cost": 25.00},
    {"service": "Artifact Registry", "cost": 45.50},
    {"service": "Cloud Storage", "cost": 100.00},
    {"service": "Kubernetes Engine", "cost": 150.00},
    {"service": "Compute Engine", "cost": 350.00},
    {"service": "BigQuery", "cost": 500.00},
]

USER_QUERY = "List down all my GCP services in ascending order with cost"


# --------------------------------------------------
# 3. PROMPT GENERATION
# --------------------------------------------------

def build_prompt(data, user_query):
    """
    Construct the prompt that instructs Gemini to select
    an appropriate visualization and return structured JSON.
    """

    prompt = f"""
You are a data visualization assistant.

Your task is to analyze the provided data and user query,
then generate a suitable visualization configuration.

USER QUERY:
{user_query}

INPUT DATA:
{json.dumps(data, indent=2)}

Choose one visualization type:

1. table
   Use when the user asks to list, display, compare,
   or sort data.

2. bar
   Use when comparing values across categories.

3. line
   Use when showing trends over time or ordered sequences.

4. pie
   Use when showing proportions or percentage distributions.

Return ONLY valid JSON.

Use this exact structure:

{{
    "visualisation_type": "table",
    "title": "GCP Service Costs",
    "x_axis": "service",
    "y_axis": "cost",
    "data": [
        {{
            "service": "Cloud Functions",
            "cost": 25.00
        }}
    ]
}}

IMPORTANT RULES:

- Preserve the original input data and values.
- Do not invent or remove records.
- Use the appropriate visualization type.
- Do not include Markdown code fences.
- Do not include explanations outside the JSON.
- Keep the x_axis and y_axis field names consistent
  with the input data.
- Do not calculate or modify costs.
"""

    return prompt


# --------------------------------------------------
# 4. GEMINI RESPONSE GENERATION
# --------------------------------------------------

def generate_visualization_config(data, user_query):
    """
    Send the prompt to Gemini and retrieve its JSON response.
    """

    client = get_gemini_client()

    prompt = build_prompt(data, user_query)

    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=prompt,
        config={
            "response_mime_type": "application/json",
            "temperature": 0.1,
        },
    )

    if not response.text:
        raise ValueError("Gemini returned an empty response.")

    try:
        config = json.loads(response.text)
    except json.JSONDecodeError as error:
        raise ValueError(
            "Gemini returned an invalid JSON response."
        ) from error

    validate_config(config)

    return config


# --------------------------------------------------
# 5. RESPONSE VALIDATION
# --------------------------------------------------

def validate_config(config):
    """
    Validate the structure and values returned by Gemini
    before using them to display a table or chart.
    """

    if not isinstance(config, dict):
        raise ValueError("Response must be a JSON object.")

    required_fields = [
        "visualisation_type",
        "title",
        "x_axis",
        "y_axis",
        "data",
    ]

    for field in required_fields:
        if field not in config:
            raise ValueError(
                f"Missing required field: {field}"
            )

    allowed_types = ["table", "bar", "line", "pie"]

    visualization_type = config["visualisation_type"]

    if visualization_type not in allowed_types:
        raise ValueError(
            f"Unsupported visualization type: {visualization_type}"
        )

    if not isinstance(config["data"], list) or not config["data"]:
        raise ValueError("Data must be a non-empty list.")

    x_axis = config["x_axis"]
    y_axis = config["y_axis"]

    if not isinstance(x_axis, str) or not isinstance(y_axis, str):
        raise ValueError("Axis names must be strings.")

    for index, item in enumerate(config["data"]):

        if not isinstance(item, dict):
            raise ValueError(
                f"Data record at index {index} must be an object."
            )

        if x_axis not in item:
            raise ValueError(
                f"Missing x-axis field '{x_axis}' "
                f"in data record {index}."
            )

        if y_axis not in item:
            raise ValueError(
                f"Missing y-axis field '{y_axis}' "
                f"in data record {index}."
            )

        if visualization_type != "table":

            value = item[y_axis]

            if (
                isinstance(value, bool)
                or not isinstance(value, (int, float))
                or not math.isfinite(value)
            ):
                raise ValueError(
                    f"Invalid numeric value for '{y_axis}' "
                    f"in data record {index}."
                )

    if visualization_type == "pie":
        values = [item[y_axis] for item in config["data"]]

        if any(value < 0 for value in values):
            raise ValueError(
                "Pie chart values cannot be negative."
            )

        if sum(values) <= 0:
            raise ValueError(
                "Pie chart values must have a positive total."
            )

    return True


# --------------------------------------------------
# 6. QUERY-BASED SORTING
# --------------------------------------------------

def apply_query_sorting(config, user_query):
    """
    Apply sorting in Python instead of relying on Gemini
    to return records in the correct order.
    """

    query = user_query.lower()

    x_axis = config["x_axis"]
    y_axis = config["y_axis"]

    data = config["data"]

    ascending_keywords = [
        "ascending",
        "lowest first",
        "smallest first",
        "low to high",
    ]

    descending_keywords = [
        "descending",
        "highest first",
        "largest first",
        "high to low",
    ]

    if any(keyword in query for keyword in ascending_keywords):

        if all(
            isinstance(item[y_axis], (int, float))
            and not isinstance(item[y_axis], bool)
            for item in data
        ):
            config["data"] = sorted(
                data,
                key=lambda item: item[y_axis],
            )

    elif any(keyword in query for keyword in descending_keywords):

        if all(
            isinstance(item[y_axis], (int, float))
            and not isinstance(item[y_axis], bool)
            for item in data
        ):
            config["data"] = sorted(
                data,
                key=lambda item: item[y_axis],
                reverse=True,
            )

    return config


# --------------------------------------------------
# 7. TABLE DISPLAY
# --------------------------------------------------

def display_table(config):
    """
    Display the selected data as a simple table.
    """

    x_axis = config["x_axis"]
    y_axis = config["y_axis"]

    print("\n" + config["title"])
    print("-" * 50)

    print(f"{x_axis:<25} | {y_axis:<15}")
    print("-" * 50)

    for item in config["data"]:

        x_value = str(item[x_axis])
        y_value = str(item[y_axis])

        print(f"{x_value:<25} | {y_value:<15}")

    print("-" * 50)


# --------------------------------------------------
# 8. CHART GENERATION
# --------------------------------------------------

def plot_chart(config):
    """
    Generate the chart selected by Gemini.
    """

    visualization_type = config["visualisation_type"]

    x_axis = config["x_axis"]
    y_axis = config["y_axis"]

    data = config["data"]

    labels = [item[x_axis] for item in data]
    values = [item[y_axis] for item in data]

    plt.figure(figsize=(10, 6))

    if visualization_type == "bar":

        plt.bar(labels, values)

        plt.xlabel(x_axis)
        plt.ylabel(y_axis)
        plt.title(config["title"])

        plt.xticks(rotation=30, ha="right")

    elif visualization_type == "line":

        plt.plot(
            labels,
            values,
            marker="o",
        )

        plt.xlabel(x_axis)
        plt.ylabel(y_axis)
        plt.title(config["title"])

        plt.xticks(rotation=30, ha="right")

    elif visualization_type == "pie":

        plt.pie(
            values,
            labels=labels,
            autopct="%1.1f%%",
            startangle=90,
        )

        plt.title(config["title"])
        plt.axis("equal")

    else:
        raise ValueError(
            f"Cannot plot visualization type: {visualization_type}"
        )

    plt.tight_layout()
    plt.show()
    plt.close()


# --------------------------------------------------
# 9. MAIN EXECUTION
# --------------------------------------------------

def main():

    try:

        print("\nGenerating visualization configuration...")

        # Step 1: Get structured configuration from Gemini
        config = generate_visualization_config(
            SAMPLE_DATA,
            USER_QUERY,
        )

        # Step 2: Apply deterministic sorting in Python
        config = apply_query_sorting(
            config,
            USER_QUERY,
        )

        # Step 3: Display the selected output
        visualization_type = config["visualisation_type"]

        if visualization_type == "table":

            display_table(config)

        else:

            plot_chart(config)

    except ValueError as error:

        print(f"\nConfiguration error: {error}")

    except Exception as error:

        print(f"\nUnexpected error: {error}")


if __name__ == "__main__":
    main()
