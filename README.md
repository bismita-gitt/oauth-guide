
# OAuth Setup Guide

An OAuth research and documentation application built with Python and Streamlit. It helps developers and AI agent builders understand OAuth app registration, authentication requirements, provider verification, approval processes, setup effort, and integration responsibilities.

## Features

- Search for an application by name or official website.
- Browse curated OAuth guides for Google Analytics, Slack, and HubSpot.
- Discover official provider OAuth documentation.
- Search Composio documentation for toolkit authentication information.
- Retrieve and extract documentation from official websites.
- Generate evidence-based OAuth guides using Python.
- Generate AI-powered OAuth guides using Google Gemini.
- Extract OAuth endpoints, scopes, credentials, redirect URI requirements, and verification information.
- Estimate setup difficulty, active effort, and confidence.
- Identify potential blockers and missing information.
- Distinguish AI agent responsibilities from developer responsibilities.
- Download generated guides in Markdown format.

## Technology Stack

- **Language:** Python
- **Frontend:** Streamlit
- **AI:** Google Gemini API
- **Documentation Search:** DuckDuckGo Search
- **Web Extraction:** Requests, Trafilatura
- **Environment Management:** python-dotenv

## Project Structure

```text
oauth-guide/
│
├── app.py
├── research.py
├── README.md
├── requirements.txt
│
└── guides/
    ├── google_analytics.py
    ├── hubspot.py
    └── slack.py

```

## Python Research Engine

Developed a Python-based OAuth documentation research workflow alongside the Gemini AI-generated guide approach.

The goal is to compare documentation extraction and AI-generated research in terms of accuracy, completeness, source traceability, and reliability.

## Key Decisions

- Combined curated guides for Google Analytics, HubSpot, and Slack with dynamic OAuth research for other applications.
- Used official provider documentation and Composio documentation as the primary research sources.
- Included both Python-based evidence extraction and Gemini-generated guides.
- Distinguished Composio-managed OAuth from developer-owned OAuth applications.
- Separated verified information, reasonable assumptions, and estimates to avoid presenting uncertain details as facts.
- Included source links so developers can validate the guidance.

## Setup Instructions

**Live Application:** https://oapp-guide-uhavdg8nhvzvjrztqpbb2x.streamlit.app/

1. Clone the repository.
   gh repo clone bismita-gitt/oauth-guide

2. Install dependencies:

   pip install -r requirements.txt

3. Create a `.env` file in the project root:

   GEMINI_API_KEY=your_api_key
   GEMINI_MODEL=your_model_name

4. Run the application:

   streamlit run app.py



## Limitations

- Documentation research does not perform a complete live OAuth authorization or token exchange.
- Verification depends on the availability and quality of the retrieved documentation.
- Setup-time estimates are indicative, not measured results.
- Approval waiting times are reported as unknown when official documentation does not specify them.
- Provider requirements and Composio managed OAuth availability can change; generated guides should be revalidated before implementation.
- Unfamiliar applications may require the developer to provide the official website or documentation URL.
