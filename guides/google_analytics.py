
"""Curated Google Analytics OAuth starter guide."""

GOOGLE_ANALYTICS_GUIDE = {
    "difficulty": "Medium",
    "effort": "2–4 hours (estimate; depends on implementation)",
    "approval": "Depends on OAuth audience and scopes",
    "developer_setup": [
        "Create or select a Google Cloud project.",
        "Enable the Google Analytics Data API if your integration uses reporting data.",
        "Configure the OAuth consent screen with the application name, support email and audience.",
        "Create an OAuth client ID for the correct application type.",
        "Register the exact authorised redirect URI used by your integration.",
        "Store the client secret securely. Never expose it in browser-side code.",
    ],
    "agent_integration": [
        "Identify the required Google Analytics API and available operations.",
        "Use the Google Analytics Data API to retrieve reporting data.",
        "Determine the minimum OAuth scopes required for the agent's tasks.",
        "If using Composio, check its current Google Analytics toolkit and managed authentication documentation.",
        "The developer must configure the provider OAuth application and credentials unless an applicable managed OAuth option is available.",
    ],
    "user_authorisation": [
        "The user selects Connect Google Analytics in the application.",
        "Redirect the user to Google's OAuth authorization flow with the required scopes.",
        "Validate the state parameter when Google redirects the user to the registered callback.",
        "Exchange the authorization code for access and refresh tokens.",
        "Store tokens securely and handle refresh-token expiry or revocation.",
        "Use the connected account to make authorised Google Analytics API requests.",
    ],
    "verification": [
        "Check whether the OAuth application is in Testing or Production.",
        "External users may be restricted while the application remains in Testing.",
        "Check whether the selected scopes are sensitive or restricted and require verification.",
        "Prepare the requested application information and verification materials if applicable.",
        "Approval waiting time depends on Google's review process and is not guaranteed.",
    ],
    "troubleshooting": [
        "Redirect URI mismatch: compare the registered URI with the callback exactly.",
        "Invalid scope: check the requested Google Analytics API permissions.",
        "Access denied: verify the Google account has access to the relevant Analytics property.",
        "API error: confirm that the Google Analytics Data API is enabled in the correct project.",
        "Token exchange failure: check the authorization code, client credentials and redirect URI.",
        "Refresh-token failure: check expiry, revocation and offline access requirements.",
    ],
    "sources": [
        ("Google OAuth 2.0 documentation",
         "https://developers.google.com/identity/protocols/oauth2"),
        ("Google Analytics Data API",
         "https://developers.google.com/analytics/devguides/reporting/data/v1"),
        ("Google OAuth verification",
         "https://support.google.com/cloud/answer/13463073"),
        ("Google OAuth consent screen",
         "https://developers.google.com/workspace/guides/configure-oauth-consent"),
    ],
    "note": (
        "Curated starter guide. Re-check current provider documentation before "
        "implementation. Estimates are illustrative, not guaranteed."
    ),
}


def display_static_guide(st, app_name, guide=None):
    guide = guide or GOOGLE_ANALYTICS_GUIDE
    st.success("Curated starter guide")
    st.markdown(f"**Difficulty:** {guide['difficulty']}")
    st.markdown(f"**Estimated active setup effort:** {guide['effort']}")
    st.markdown(f"**Approval:** {guide['approval']}")

    sections = [
        ("1. Developer setup", "developer_setup"),
        ("2. Agent/tool integration", "agent_integration"),
        ("3. User authorisation and connection", "user_authorisation"),
        ("4. Verification and approval", "verification"),
        ("5. Troubleshooting", "troubleshooting"),
    ]
    for heading, key in sections:
        st.markdown(f"## {heading}")
        for item in guide[key]:
            st.markdown(f"- {item}")

    st.markdown("## Sources")
    for title, url in guide["sources"]:
        st.markdown(f"- [{title}]({url})")
    st.info(guide["note"])
