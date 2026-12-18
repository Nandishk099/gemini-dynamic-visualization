
# Gemini Dynamic Data Visualization

An AI-powered data visualization application that uses Google's Gemini API to interpret natural-language queries and generate structured JSON configurations for displaying data as tables and charts.

## Project Overview

This project demonstrates how Generative AI can be integrated into a Python application to make data visualization more flexible and user-friendly.

Instead of manually selecting a visualization type, users can provide a natural-language query. Gemini analyzes the query and input data, then returns a structured JSON configuration describing the appropriate visualization.

Python processes and validates the response before rendering the final output using Matplotlib.

## Problem Statement

Traditional data visualization applications often require users to manually select chart types, configure axes, and prepare data.

This project explores a more flexible approach where users can describe what they want using natural language, while an LLM helps determine how the data should be presented.

## Key Features

- Natural-language query processing using Gemini.
- AI-based visualization type selection.
- Structured JSON response generation.
- JSON parsing and validation.
- Python-based ascending and descending sorting.
- Tabular data presentation.
- Bar chart generation.
- Line chart generation.
- Pie chart generation.
- Environment-based API key management.
- Automated testing using pytest.

## Application Workflow

1. User provides input data and a natural-language query.
2. Python constructs a prompt containing the query and data.
3. Gemini analyzes the request and generates a JSON visualization configuration.
4. Python parses and validates the generated JSON.
5. Python applies deterministic sorting when requested.
6. The application displays the result as a table or chart.

## Architecture

```text
User Query + Input Data
          |
          v
    Prompt Builder
          |
          v
      Gemini API
          |
          v
   JSON Configuration
          |
          v
  JSON Parsing & Validation
          |
          v
   Query-Based Sorting
          |
          v
 Visualization Renderer
          |
     +----+----+
     |         |
     v         v
   Table     Charts
             / | \
          Bar Line Pie
```

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application development |
| Google Gemini API | Natural-language understanding and JSON generation |
| Google Gen AI SDK | Gemini API integration |
| Matplotlib | Data visualization |
| python-dotenv | Environment variable management |
| pytest | Automated testing |

## Project Structure

```text
gemini-dynamic-visualization/
│
├── main.py
├── .env
├── .env.example
├── .gitignore
├── requirements.txt
├── README.md
│
└── tests/
    └── test_visualization.py
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Nandishk099/gemini-dynamic-visualization.git
```

### 2. Navigate to the project directory

```bash
cd gemini-dynamic-visualization
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure environment variables

Create a `.env` file in the project root directory.

Add your Gemini API key and model configuration:

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=your_available_gemini_model
```

The `.env` file is excluded from Git to protect API credentials.

### 6. Run the application

```bash
python main.py
```

## Running Tests

Execute the automated tests using:

```bash
python -m pytest -v
```

The tests cover:

- Valid visualization configurations.
- Invalid visualization types.
- Missing axis fields.
- Ascending sorting.
- Descending sorting.

## Current Limitations

- Uses predefined sample data rather than live GCP billing data.
- Supports a limited set of visualization types.
- Visualization configuration depends on the Gemini response.
- JSON validation currently uses application-level checks rather than a formal API-enforced JSON schema.
- Sorting currently supports numeric values on the selected Y-axis.

## Future Improvements

- Integrate with BigQuery and Google Cloud Billing APIs.
- Support dynamic data uploads such as CSV and Excel.
- Add more visualization types.
- Implement formal JSON Schema validation.
- Introduce a Streamlit or web-based user interface.
- Add data filtering and aggregation.
- Improve error handling and visualization recommendations.

## Security

- API credentials are stored in environment variables.
- The `.env` file must never be committed to Git.
- The `.env.example` file provides a safe configuration template.

## Author

**Nandish K**

GitHub: [Nandishk099](https://github.com/Nandishk099)
