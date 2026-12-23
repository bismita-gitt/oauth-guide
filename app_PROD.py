
"""OAuth Setup Guide — Streamlit application."""

import re
from urllib.parse import urlparse

import requests
import streamlit as st
import trafilatura
from dotenv import load_dotenv
from guides.google_analytics import (
    GOOGLE_ANALYTICS_GUIDE,
    display_static_guide,
)
from guides.hubspot import (
    HUBSPOT_GUIDE,
)
from guides.slack import (
    SLACK_GUIDE,
)



from research import (
    build_python_guide,
)



try:
    from ddgs import DDGS
except ImportError:
    try:
        from duckduckgo_search import DDGS
    except ImportError:
        DDGS = None

import os
try:
    from google import genai
except ImportError:
    genai = None


load_dotenv()

st.set_page_config(
    page_title="OAuth Setup Guide",
    page_icon="🔐",
    layout="wide",
)

REQUEST_HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; OAuthSetupGuide/1.0)"
}

MAX_SEARCH_RESULTS = 10
MAX_DOCUMENTS_TO_READ = 10
APP_MAX_DOCUMENT_CHARS = 6000
SEARCH_TIMEOUT = 12
GEMINI_DEFAULT_MODEL = st.secrets["GEMINI_MODEL"]


# ---------------------------------------------------------------------
# Official documentation fallbacks
# ---------------------------------------------------------------------

FALLBACK_DOCS = {
    "mailchimp": [
        ("Mailchimp OAuth 2",
         "https://mailchimp.com/developer/marketing/api-concepts/authentication/oauth-2/"),
        ("Set up a Mailchimp OAuth app",
         "https://mailchimp.com/developer/marketing/build/start-developing/set-up-an-oauth-app"),
        ("Mailchimp API authentication",
         "https://mailchimp.com/developer/marketing/api-concepts/authentication/"),
    ],
    "asana": [
        ("Asana OAuth documentation",
         "https://developers.asana.com/docs/oauth"),
        ("Asana API authentication",
         "https://developers.asana.com/docs/authentication"),
    ],
    "slack": [
        ("Slack OAuth documentation",
         "https://api.slack.com/authentication/oauth-v2"),
        ("Slack OAuth scopes",
         "https://api.slack.com/scopes"),
    ],
    "hubspot": [
        ("HubSpot OAuth documentation",
         "https://developers.hubspot.com/docs/apps/developer-platform/build-apps/authentication/oauth"),
    ],
    "googleanalytics": [
        ("Google OAuth 2.0",
         "https://developers.google.com/identity/protocols/oauth2"),
        ("Google Analytics Data API",
         "https://developers.google.com/analytics/devguides/reporting/data/v1"),
    ],
    "google": [
        ("Google OAuth 2.0",
         "https://developers.google.com/identity/protocols/oauth2"),
    ],
    "notion": [
        ("Notion OAuth documentation",
         "https://developers.notion.com/docs/authorization"),
    ],
    "github": [
        ("GitHub OAuth documentation",
         "https://docs.github.com/en/apps/oauth-apps/building-oauth-apps/authorizing-oauth-apps"),
    ],
    "dropbox": [
        ("Dropbox OAuth guide",
         "https://developers.dropbox.com/oauth-guide"),
    ],
    "microsoft": [
        ("Microsoft identity platform OAuth",
         "https://learn.microsoft.com/en-us/entra/identity-platform/v2-oauth2-auth-code-flow"),
    ],
    "zoom": [
        ("Zoom OAuth documentation",
         "https://developers.zoom.us/docs/integrations/oauth/"),
    ],
    "airtable": [
        ("Airtable OAuth documentation",
         "https://airtable.com/developers/web/api/oauth-reference"),
    ],
}


# ---------------------------------------------------------------------
# URL utilities
# ---------------------------------------------------------------------

def get_domain(url):
    if not url:
        return ""

    url = url.strip()

    if not url.startswith(("http://", "https://")):
        url = "https://" + url

    hostname = urlparse(url).netloc.lower()
    return hostname[4:] if hostname.startswith("www.") else hostname


def is_from_domain(url, allowed_domain):
    hostname = get_domain(url)
    allowed = get_domain(allowed_domain)

    return bool(
        hostname
        and allowed
        and (hostname == allowed or hostname.endswith("." + allowed))
    )


def unique_results(items):
    seen = set()
    output = []

    for item in items:
        url = item.get("url", "").strip()

        if not url or url in seen:
            continue

        seen.add(url)
        output.append(item)

    return output


# ---------------------------------------------------------------------
# Documentation search
# ---------------------------------------------------------------------

def search_oauth_sources(app_name, app_website=""):

    if not app_website and app_name.startswith(("http://", "https://")):
        app_website = app_name

    app_key = re.sub(r"[^a-z0-9]", "", app_name.lower())

    aliases = {
        "mailchimp": ["mailchimp"],
        "asana": ["asana"],
        "slack": ["slack"],
        "hubspot": ["hubspot"],
        "googleanalytics": ["googleanalytics", "google analytics"],
        "google": ["google"],
        "notion": ["notion"],
        "github": ["github"],
        "dropbox": ["dropbox"],
        "microsoft": ["microsoft"],
        "zoom": ["zoom"],
        "airtable": ["airtable"],
    }

    matched_fallbacks = [
        key for key, values in aliases.items()
        if app_key in [
            re.sub(r"[^a-z0-9]", "", alias.lower())
            for alias in values
        ]
    ]

    if "googleanalytics" in matched_fallbacks:
        matched_fallbacks = ["googleanalytics"]

    allowed_provider_domains = set()

    if app_website:
        domain = get_domain(app_website)
        if domain:
            allowed_provider_domains.add(domain)

    for key in matched_fallbacks:
        for _, url in FALLBACK_DOCS.get(key, []):
            domain = get_domain(url)
            if domain:
                allowed_provider_domains.add(domain)

    if not allowed_provider_domains:
        raise ValueError(
            "I cannot verify the official provider domain. "
            "Please enter the provider's official website."
        )

    results = []
    errors = []

    def add_result(title, url, source_type, snippet=""):

        if not url or not url.startswith(("http://", "https://")):
            return

        if source_type == "provider":
            if not any(
                is_from_domain(url, domain)
                for domain in allowed_provider_domains
            ):
                return
            allowed_domains = list(allowed_provider_domains)

        elif source_type == "composio":
            if not is_from_domain(url, "composio.dev"):
                return
            allowed_domains = ["composio.dev"]

        else:
            return

        results.append({
            "title": title,
            "url": url,
            "snippet": snippet,
            "source_type": source_type,
            "allowed_domains": allowed_domains,
        })

    # Add known official provider documentation first.
    for key in matched_fallbacks:
        for title, url in FALLBACK_DOCS.get(key, []):
            add_result(
                title,
                url,
                "provider",
                "Built-in official provider documentation.",
            )

    if DDGS is not None:

        # Search official provider documentation.
        for domain in allowed_provider_domains:

            queries = [
                f"site:{domain} OAuth authentication",
                f"site:{domain} OAuth authorization code token",
                f"site:{domain} OAuth app redirect URI scopes",
            ]

            for query in queries:
                try:
                    with DDGS(timeout=SEARCH_TIMEOUT) as ddgs:
                        search_results = ddgs.text(
                            query,
                            max_results=5,
                        )

                    for item in search_results or []:

                        if isinstance(item, list):
                            item = next(
                                (x for x in item if isinstance(x, dict)),
                                None,
                            )

                        if not isinstance(item, dict):
                            continue

                        url = (
                            item.get("href")
                            or item.get("url")
                            or ""
                        ).strip()

                        add_result(
                            item.get("title", "Provider documentation"),
                            url,
                            "provider",
                            item.get("body", ""),
                        )

                except Exception as exc:
                    errors.append(f"Provider search: {str(exc)[:120]}")

        # Search Composio separately using multiple queries.
        composio_queries = [
            f"site:docs.composio.dev {app_name} toolkit",
            f"site:docs.composio.dev {app_name} authentication OAuth",
            f"site:composio.dev {app_name} integration toolkit auth",
        ]

        for query in composio_queries:
            try:
                with DDGS(timeout=SEARCH_TIMEOUT) as ddgs:
                    composio_results = ddgs.text(
                        query,
                        max_results=5,
                    )

                for item in composio_results or []:

                    if isinstance(item, list):
                        item = next(
                            (x for x in item if isinstance(x, dict)),
                            None,
                        )

                    if not isinstance(item, dict):
                        continue

                    url = (
                        item.get("href")
                        or item.get("url")
                        or ""
                    ).strip()

                    add_result(
                        item.get("title", "Composio documentation"),
                        url,
                        "composio",
                        item.get("body", ""),
                    )

            except Exception as exc:
                errors.append(f"Composio search: {str(exc)[:120]}")

    else:
        errors.append("DDGS package is not installed.")

    results = unique_results(results)

    provider_results = [
        r for r in results if r["source_type"] == "provider"
    ]

    composio_results = [
        r for r in results if r["source_type"] == "composio"
    ]

    # Keep Composio pages near the beginning so they are not
    # excluded by the documentation reading limit.
    final_results = (
        composio_results[:3] + provider_results[:7]
    )[:MAX_SEARCH_RESULTS]

    if not final_results:
        raise RuntimeError(
            "No official provider or Composio documentation was found. "
            "Check the official website URL and try again."
        )

    return final_results



# ---------------------------------------------------------------------
# Documentation retrieval
# ---------------------------------------------------------------------

def read_documentation_pages(search_results):

    documents = []

    if isinstance(search_results, dict):
        search_results = search_results.get("results", [])

    if not isinstance(search_results, list):
        raise TypeError("Expected a list of search results.")

    # Read Composio and provider documentation separately.
    composio_results = [
        r for r in search_results
        if isinstance(r, dict) and r.get("source_type") == "composio"
    ]

    provider_results = [
        r for r in search_results
        if isinstance(r, dict) and r.get("source_type") == "provider"
    ]

    ordered_results = composio_results + provider_results

    for result in ordered_results[:MAX_DOCUMENTS_TO_READ]:

        url = result.get("url") or result.get("href", "")

        if not url:
            continue

        document = {
            "title": result.get("title", "Untitled document"),
            "url": url,
            "source_type": result.get("source_type", "unknown"),
            "status": "Not retrieved",
            "content": "",
            "snippet": result.get("snippet", ""),
        }

        try:
            parsed_url = urlparse(url)

            if parsed_url.scheme not in ("http", "https"):
                document["status"] = "Skipped: invalid URL"
                documents.append(document)
                continue

            response = requests.get(
                url,
                headers=REQUEST_HEADERS,
                timeout=18,
            )
            response.raise_for_status()

            final_url = response.url
            allowed_domains = result.get("allowed_domains", [])

            if not any(
                is_from_domain(final_url, domain)
                for domain in allowed_domains
            ):
                document["status"] = (
                    "Skipped: redirected outside allowed domains"
                )
                documents.append(document)
                continue

            content_type = response.headers.get(
                "Content-Type", ""
            ).lower()

            if "html" not in content_type:
                document["status"] = "Skipped: response was not HTML"
                documents.append(document)
                continue

            content = trafilatura.extract(
                response.text,
                include_links=True,
                include_tables=True,
                favor_precision=True,
            ) or ""

            if not content:
                content = re.sub(
                    r"<(script|style|nav|footer|header)[^>]*>.*?</\1>",
                    " ",
                    response.text,
                    flags=re.IGNORECASE | re.DOTALL,
                )
                content = re.sub(r"<[^>]+>", " ", content)
                content = re.sub(r"\s+", " ", content).strip()

            if content:
                document["content"] = content[:APP_MAX_DOCUMENT_CHARS]
                document["status"] = "Content extracted"
            else:
                document["status"] = "No extractable text"

        except Exception as exc:
            document["status"] = f"Failed: {str(exc)[:140]}"

        documents.append(document)

    return documents



# ---------------------------------------------------------------------
# OAuth evidence extraction
# ---------------------------------------------------------------------

def find_context_matches(text, pattern, window=240, limit=5):

    matches = []

    for match in re.finditer(pattern, text, flags=re.IGNORECASE):
        start = max(0, match.start() - 100)
        end = min(len(text), match.end() + window)

        excerpt = re.sub(
            r"\s+", " ", text[start:end]
        ).strip()

        if excerpt and excerpt not in matches:
            matches.append(excerpt)

        if len(matches) >= limit:
            break

    return matches


def extract_oauth_information(documents):

    patterns = {
        "Authorization endpoint": (
            r"\b(authorization endpoint|authorization URL|"
            r"authorize URL|authorize endpoint)\b|"
            r"https?://[^\s<>\"']*(?:authorize|authorization)[^\s<>\"']*"
        ),
        "Token endpoint": (
            r"\b(token endpoint|token URL|access token endpoint)\b|"
            r"https?://[^\s<>\"']*token[^\s<>\"']*"
        ),
        "OAuth scopes / permissions": (
            r"\b(scope|scopes|permissions|permission)\b"
        ),
        "Redirect URI / callback": (
            r"\b(redirect URI|redirect URL|callback URL|"
            r"callback URI|redirect endpoint)\b"
        ),
        "Client credentials": (
            r"\b(client ID|client secret|client credentials|"
            r"OAuth credentials)\b"
        ),
        "App registration": (
            r"\b(developer console|developer portal|app registration|"
            r"create an app|register an application|OAuth app)\b"
        ),
        "Verification / approval": (
            r"\b(verification|verified|app review|approval|"
            r"production access|publishing status|"
            r"restricted scope|sensitive scope)\b"
        ),
        "Authorization flow": (
            r"\b(authorization code|auth code|PKCE|refresh token|"
            r"access token|token exchange)\b"
        ),
    }

    extracted = {}

    for field, pattern in patterns.items():

        evidence = []
        seen_excerpts = set()

        for doc in documents:

            content = doc.get("content", "")

            if not content:
                continue

            if doc.get("source_type") not in ("provider", "composio"):
                continue

            # Avoid treating webhook-only documentation as OAuth evidence.
            if (
                "webhook" in (
                    doc.get("title", "") + " " + doc.get("url", "")
                ).lower()
                and not re.search(
                    r"\bOAuth\b|\baccess token\b|\bauthorization code\b",
                    content,
                    re.IGNORECASE,
                )
            ):
                continue

            for excerpt in find_context_matches(
                content, pattern, limit=3
            ):

                excerpt_key = re.sub(
                    r"\s+", " ", excerpt
                ).strip().lower()

                if excerpt_key in seen_excerpts:
                    continue

                seen_excerpts.add(excerpt_key)

                evidence.append({
                    "excerpt": excerpt,
                    "source_title": doc["title"],
                    "source_url": doc["url"],
                    "source_type": doc["source_type"],
                })

        extracted[field] = evidence

    return extracted


# ---------------------------------------------------------------------
# Gemini AI guide generation
# ---------------------------------------------------------------------

def research_oauth_with_gemini(
    app_name,
    documents,
    api_key=None,
    model=None,
):

    api_key = st.secrets["GEMINI_API_KEY"]


    if not api_key:
        raise ValueError(
            "GEMINI_API_KEY is not configured in your .env file."
        )

    if genai is None:
        raise ImportError(
            "Install google-genai using: pip install -U google-genai"
        )

    document_context = "\n\n".join(
        f"DOCUMENT: {doc['title']}\n"
        f"URL: {doc['url']}\n"
        f"SOURCE TYPE: {doc['source_type']}\n"
        f"STATUS: {doc['status']}\n"
        f"CONTENT:\n{doc['content'][:APP_MAX_DOCUMENT_CHARS]}"
        for doc in documents
        if doc.get("content")
    )

    if not document_context:
        raise ValueError(
            "No documentation text was successfully retrieved."
        )

    prompt = f"""
You are an OAuth setup research agent investigating {app_name}.

Create a practical and accurate guide using the retrieved documentation.

SOURCE RULES:
1. Use supplied retrieved documentation as primary evidence.
2. Provider OAuth requirements must come from official provider documentation.
3. Composio information must come from official Composio documentation.
4. Do not use one provider's documentation to explain another provider.
5. Ignore irrelevant content.
6. Do not invent endpoints, scopes, credentials, requirements or timelines.
7. Do not treat search snippets as proof.
8. Include source URLs for factual claims.
9. If information is missing, say it was not found.
10. Do not claim an OAuth flow was tested unless it was actually tested.
11. Separate active setup effort from approval waiting time.
12. Distinguish agent responsibilities from developer responsibilities.
13. Do not present generic OAuth advice as a confirmed provider requirement.

14. If retrieved official Composio documentation explicitly lists the
exact toolkit in its managed OAuth directory, report:
"Composio-managed OAuth: Available."

15. Clearly distinguish:
- Composio-managed OAuth: Composio provides the managed OAuth
  connection infrastructure.
- Custom OAuth: The developer uses their own provider-created
  OAuth application and credentials.

Do not confuse managed OAuth availability with the requirement
to create your own OAuth application. Explain that the developer
may choose between the supported authentication approaches,
subject to the toolkit's documented capabilities.

If the exact toolkit is not found in retrieved documentation,
report managed OAuth availability as "Not confirmed".

16. If no Composio documentation was successfully retrieved,
explicitly state that Composio documentation retrieval failed.
Do not interpret missing documentation as evidence that Composio
does not support the toolkit.

17. Estimate active setup time separately from external approval.
18. Explain the assumptions behind every time estimate.
19. Identify potential blockers and dependencies.
20. If the evidence is insufficient, label the estimate low confidence rather than inventing requirements or timelines.

Use these main sections:

# {app_name} OAuth Setup Guide

## 1. Developer setup
Cover developer account, registration portal, OAuth application creation,
client credentials, API enablement, scopes, authorization/token endpoints
and redirect URI requirements.

## 2. Agent/tool integration
Explain whether Composio supports managed OAuth for this exact toolkit.
Do not claim support without official evidence.

## 3. User authorisation and connection
Explain the end-user connection flow, callback handling, state validation,
PKCE where applicable, token exchange, secure storage, refresh and revocation.

## 4. Verification and approval
Explain documented verification requirements, testing versus production,
sensitive scopes, submission steps and approval waiting time.
If no official timeline is available, write:
"Approval waiting time: Not publicly specified."
Include:
- Setup difficulty: Easy / Medium / Hard.
- Estimated active setup time.
- Estimate confidence: High / Medium / Low.
- Potential blockers and dependencies.
- Tasks the agent can handle versus tasks requiring a developer.

Do not confuse active setup time with external approval waiting time.

## 5. Troubleshooting
Cover redirect URI mismatch, invalid scopes, access denied, token exchange,
refresh-token and API permission problems.

## Sources
List exact source titles and URLs.

## What has actually been tested
State which pages were retrieved and whether live OAuth was attempted.

## Unverified information
List what could not be confirmed.

Keep the five numbered headings exactly as written.
Do not fill gaps with guesses.

RETRIEVED DOCUMENTATION:

{document_context}
"""

    # Current Google Gen AI SDK interface.
    # Use a supported model name; configurable through the environment.
    client = genai.Client(api_key=api_key)

    response = client.models.generate_content(
        model=model or os.getenv(
            "GEMINI_MODEL", GEMINI_DEFAULT_MODEL
        ),
        contents=prompt,
    )

    guide = getattr(response, "text", None) or ""

    if not guide.strip():
        raise ValueError("Gemini returned an empty response.")

    return guide

# ---------------------------------------------------------------------
# Streamlit interface
# ---------------------------------------------------------------------

st.title("🔐 OAuth Setup Guide")
st.caption(
    "Research OAuth app setup requirements before building your integration."
)

DEFAULT_STATE = {
    "selected_app": "",
    "search_results": [],
    "search_app": "",
    "documents": [],
    "documents_app": "",
    "python_guide": "",
    "python_guide_app": "",
    "gemini_guide": "",
    "gemini_guide_app": "",
    "selected_static": False,
}

for key, value in DEFAULT_STATE.items():
    if key not in st.session_state:
        st.session_state[key] = value


def reset_research():
    st.session_state.search_results = []
    st.session_state.search_app = ""
    st.session_state.documents = []
    st.session_state.documents_app = ""
    st.session_state.python_guide = ""
    st.session_state.python_guide_app = ""
    st.session_state.gemini_guide = ""
    st.session_state.gemini_guide_app = ""
    st.session_state.selected_static = False


st.header("Find an application")

with st.form("app_search_form"):

    app_name_input = st.text_input(
        "Enter an app name or website",
        placeholder="e.g. Asana, Google Analytics, Slack, HubSpot",
    )

    app_website_input = st.text_input(
        "Official website (optional)",
        placeholder="e.g. https://asana.com",
    )

    submitted = st.form_submit_button(
        "Select application",
        type="primary",
    )

if submitted:

    cleaned_name = app_name_input.strip()

    if cleaned_name:
        st.session_state.selected_app = cleaned_name
        st.session_state.app_website = app_website_input.strip()
        reset_research()
    else:
        st.warning("Enter an application name or website.")


st.subheader("Explore sample applications")

sample_cols = st.columns(3)

for col, name in zip(
    sample_cols,
    ["Google Analytics", "Slack", "HubSpot"],
):

    with col:

        if st.button(name, use_container_width=True):

            st.session_state.selected_app = name
            st.session_state.app_website = ""
            reset_research()

            if name in [
                "Google Analytics",
                "HubSpot",
                "Slack",
            ]:
                st.session_state.selected_static = True


selected_app = st.session_state.selected_app


if selected_app:

    st.divider()
    st.header(f"Research: {selected_app}")

    if st.session_state.selected_static:

        static_guides = {
            "Google Analytics": GOOGLE_ANALYTICS_GUIDE,
            "HubSpot": HUBSPOT_GUIDE,
            "Slack": SLACK_GUIDE,
        }

        guide = static_guides.get(selected_app)

        if guide:
            display_static_guide(st, selected_app, guide)

            st.caption(
                f"This is a curated starter guide. Enter {selected_app} "
                "and its developer website in the form above to run live research."
            )

    else:

        if st.button("Find OAuth Documentation", type="primary"):

            try:
                with st.spinner(
                    f"Searching for {selected_app} OAuth documentation..."
                ):

                    results = search_oauth_sources(
                        selected_app,
                        st.session_state.get("app_website", ""),
                    )

                st.session_state.search_results = results
                st.session_state.search_app = selected_app

                st.session_state.documents = []
                st.session_state.documents_app = ""
                st.session_state.python_guide = ""
                st.session_state.python_guide_app = ""
                st.session_state.gemini_guide = ""
                st.session_state.gemini_guide_app = ""

            except Exception as exc:
                st.error(f"Search failed: {exc}")

        if st.session_state.search_app == selected_app:

            results = st.session_state.search_results

            st.subheader("Discovered documentation")

            if results:

                for result in results:

                    st.markdown(
                        f"**[{result['title']}]({result['url']})**"
                    )

                    if result.get("snippet"):
                        st.write(result["snippet"])

                    st.caption(
                        f"Source type: {result.get('source_type', 'unknown')}"
                    )

                if st.button("Read discovered documentation"):

                    try:
                        with st.spinner(
                            "Fetching and extracting documentation pages..."
                        ):

                            docs = read_documentation_pages(results)

                        st.session_state.documents = docs
                        st.session_state.documents_app = selected_app

                        st.session_state.python_guide = ""
                        st.session_state.python_guide_app = ""
                        st.session_state.gemini_guide = ""
                        st.session_state.gemini_guide_app = ""

                    except Exception as exc:
                        st.error(f"Documentation retrieval failed: {exc}")

            else:
                st.warning(
                    "No search results found. Try another app name or website."
                )

        if st.session_state.documents_app == selected_app:

            documents = st.session_state.documents

            st.subheader("Retrieved documentation")

            successful = 0

            for doc in documents:

                with st.expander(
                    f"{doc['title']} — {doc['status']}"
                ):

                    st.markdown(
                        f"[Open original page]({doc['url']})"
                    )

                    if doc.get("content"):
                        successful += 1
                        st.text(doc["content"][:5000])

                    elif doc.get("snippet"):
                        st.write(doc["snippet"])

            st.caption(
                f"{successful} of {len(documents)} pages yielded extractable text."
            )

            st.divider()
            st.subheader("Generate your guide")

            col_python, col_gemini = st.columns(2)

            with col_python:

                st.markdown("**Python research guide**")

                st.caption(
                    "Works without an LLM. Extracts evidence and marks unknowns."
                )

                if st.button(
                    "Generate Guide Using Python",
                    use_container_width=True,
                ):

                    with st.spinner(
                        "Organizing extracted OAuth evidence..."
                    ):

                        info = extract_oauth_information(documents)

                        st.session_state.python_guide = build_python_guide(
                            selected_app,
                            documents,
                            info,
                        )

                        st.session_state.python_guide_app = selected_app

            with col_gemini:

                st.markdown("**Gemini AI research guide**")

                st.caption(
                    "Optional. Requires a working Gemini API key and quota."
                )

                if st.button(
                    "Generate AI OAuth Guide",
                    type="primary",
                    use_container_width=True,
                ):

                    try:

                        with st.spinner(
                            f"Gemini is analysing {selected_app}..."
                        ):

                            guide = research_oauth_with_gemini(
                                selected_app,
                                documents,
                            )

                        st.session_state.gemini_guide = guide
                        st.session_state.gemini_guide_app = selected_app

                    except Exception as exc:

                        st.error(f"Gemini research failed: {exc}")

                        st.info(
                            "The Python guide remains available. "
                            "Use 'Generate Guide Using Python'."
                        )

            if (
                st.session_state.python_guide_app == selected_app
                and st.session_state.python_guide
            ):

                st.divider()
                st.header("Python-generated OAuth Guide")

                st.markdown(st.session_state.python_guide)

                safe_name = re.sub(
                    r"[^a-zA-Z0-9_-]+",
                    "_",
                    selected_app.lower(),
                )

                st.download_button(
                    "Download Python OAuth Guide",
                    data=st.session_state.python_guide,
                    file_name=f"{safe_name}_oauth_guide_python.md",
                    mime="text/markdown",
                    key="download_python_guide",
                )

            if (
                st.session_state.gemini_guide_app == selected_app
                and st.session_state.gemini_guide
            ):

                st.divider()
                st.header("Gemini AI-generated OAuth Guide")

                st.markdown(st.session_state.gemini_guide)

                safe_name = re.sub(
                    r"[^a-zA-Z0-9_-]+",
                    "_",
                    selected_app.lower(),
                )

                st.download_button(
                    "Download Gemini OAuth Guide",
                    data=st.session_state.gemini_guide,
                    file_name=f"{safe_name}_oauth_guide_gemini.md",
                    mime="text/markdown",
                    key="download_gemini_guide",
                )


st.divider()

st.caption(
    "Research limitation: Search results and extracted page text are leads, "
    "not proof. This application does not register OAuth apps, submit provider "
    "verification, or test live token exchange."
)
