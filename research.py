"""Documentation search, page retrieval, and OAuth evidence extraction."""

import re
from urllib.parse import urlparse

import requests
import trafilatura
try:
    from ddgs import DDGS
except ImportError:
    try:
        from duckduckgo_search import DDGS
    except ImportError:
        DDGS = None

REQUEST_HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; OAuthSetupGuide/1.0)"
}

MAX_SEARCH_RESULTS = 10
MAX_DOCUMENTS_TO_READ = 10
MAX_DOCUMENT_CHARS = 6000
SEARCH_TIMEOUT = 12

# ---------------------------------------------------------------------
# Python guide generation
# ---------------------------------------------------------------------

def format_evidence(information, fields, limit=3):

    output = []

    for field in fields:

        output.append(f"**{field}**")

        evidence = information.get(field, [])

        if evidence:
            for item in evidence[:limit]:
                output.append(
                    f'- "{item["excerpt"]}"\n'
                    f'  - Source: [{item["source_title"]}]'
                    f'({item["source_url"]})'
                )
        else:
            output.append(
                "- Not found in retrieved documentation. "
                "This does not establish that the requirement does not exist."
            )

    return "\n\n".join(output)


def get_source_list(documents):

    sources = []
    seen = set()

    for doc in documents:

        url = doc.get("url", "")

        if url and url not in seen:
            seen.add(url)
            sources.append(f'- [{doc["title"]}]({url})')

    return "\n".join(sources) if sources else "- No source pages retrieved."


def build_python_guide(app_name, documents, information):

    readable_docs = [
        d for d in documents if d.get("content")
    ]

    provider_docs = [
        d for d in readable_docs
        if d.get("source_type") == "provider"
    ]

    composio_docs = [
        d for d in readable_docs
        if d.get("source_type") == "composio"
    ]

    developer_setup = format_evidence(
        information,
        [
            "App registration",
            "Client credentials",
            "Authorization endpoint",
            "Token endpoint",
            "OAuth scopes / permissions",
            "Redirect URI / callback",
        ],
    )

    user_authorisation = format_evidence(
        information,
        [
            "Authorization endpoint",
            "OAuth scopes / permissions",
            "Redirect URI / callback",
            "Authorization flow",
        ],
        limit=2,
    )

    composio_sources = "\n".join(
        f'- [{d["title"]}]({d["url"]})'
        for d in composio_docs
    ) or "- No Composio documentation successfully extracted."

    provider_sources = "\n".join(
        f'- [{d["title"]}]({d["url"]})'
        for d in provider_docs
    ) or "- No provider documentation successfully extracted."

    approval_evidence = information.get(
        "Verification / approval", []
    )

    if approval_evidence:
        approval_text = "\n".join(
            f'- "{item["excerpt"]}" ([Source]({item["source_url"]}))'
            for item in approval_evidence[:3]
        )
    else:
        approval_text = (
            "- No approval requirements found in retrieved documentation. "
            "This does not establish that approval is unnecessary."
        )

    troubleshooting = """
- **Redirect URI mismatch:** Compare the registered URI with the callback exactly.
- **Invalid scope:** Check the provider's current API permissions.
- **Access denied:** Check account permissions and application access restrictions.
- **Token exchange failure:** Check authorization code, client credentials and redirect URI.
- **Refresh-token failure:** Check expiry, revocation and refresh-token requirements.
- **API errors:** Confirm API enablement and connected-account permissions.

These are general troubleshooting suggestions, not confirmed provider-specific errors.
"""

    return f"""# {app_name} OAuth Setup Guide

> **Research mode:** Python documentation extraction. This guide organizes evidence from retrieved documentation. It does not independently verify an OAuth flow.

## 1. Developer setup

{developer_setup}

**Provider documentation retrieved**

{provider_sources}

## 2. Agent/tool integration

**Composio documentation retrieved**

{composio_sources}

A retrieved Composio page does not independently confirm managed OAuth support for this exact toolkit.

**Agent responsibilities**
- Organize official provider documentation.
- Identify documented endpoints, scopes and authentication requirements.
- Prepare an implementation checklist and flag missing information.

**Developer responsibilities**
- Create and configure the provider OAuth application where required.
- Supply and protect credentials.
- Configure redirect URIs and implement the integration.
- Confirm toolkit compatibility before relying on managed authentication.

## 3. User authorisation and connection

{user_authorisation}

**General implementation responsibilities**
- Redirect the user to the provider authorization page.
- Validate the state parameter on callback.
- Use PKCE where required by the provider and application type.
- Exchange the authorization code securely.
- Store tokens securely and handle refresh and revocation.

**Testing status:** No actual user authorization or token exchange was performed.

## 4. Verification and approval

{approval_text}

- Check testing versus production access.
- Confirm whether requested scopes require verification or review.
- Check for documented business verification requirements.

**Active setup effort:** Not assessed automatically.

**Approval waiting time:** Not publicly specified unless an official source publishes a timeline.

## 5. Troubleshooting

{troubleshooting}

## Sources

{get_source_list(readable_docs)}

## What has actually been tested

- Search performed for **{app_name}**.
- Documentation pages successfully extracted: **{len(readable_docs)} of {len(documents)} attempted**.
- Provider documentation extracted: **{len(provider_docs)} pages**.
- Composio documentation extracted: **{len(composio_docs)} pages**.
- No provider OAuth application was registered.
- No user authorization or token exchange was attempted.
- No provider verification application was submitted.

## Unverified information

- Whether retrieved documentation covers every requirement for the intended integration.
- Exact credentials, scopes and endpoints unless explicitly documented in the evidence.
- Whether Composio currently supports managed OAuth for this exact toolkit.
- Whether provider verification is mandatory for the intended use case.
- Actual provider approval waiting time.
- Actual end-to-end OAuth functionality and setup duration.
"""

