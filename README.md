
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

