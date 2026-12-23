"""Curated HubSpot OAuth starter guide."""

HUBSPOT_GUIDE = {
    "difficulty": "Medium",
    "effort": "2–4 hours (estimate; depends on implementation)",
    "approval": "Generally no public OAuth app verification process for standard scopes; access and distribution requirements depend on the app and scopes.",
    "developer_setup": [
        "Create a HubSpot developer account.",
        "Open the developer account and navigate to Apps.",
        "Create a new app and configure its name and description.",
        "Open the app's Auth settings and select OAuth as the authentication method.",
        "Register the exact redirect URI used by your integration.",
        "Identify the required OAuth scopes based on the HubSpot APIs and operations your integration needs.",
        "Obtain the OAuth client ID and client secret from the app settings.",
        "Store the client secret securely. Never expose it in browser-side code.",
    ],
    "agent_integration": [
        "Identify the required HubSpot APIs and available operations.",
        "Use the HubSpot CRM APIs to access contacts, companies, deals and other supported CRM objects.",
        "Determine the minimum OAuth scopes required for the agent's tasks.",
        "If using Composio, check its current HubSpot toolkit and managed authentication documentation.",
        "The developer must configure the provider OAuth application and credentials unless an applicable managed OAuth option is available.",
        "Use the connected HubSpot account to perform authorised CRM operations.",
    ],
    "user_authorisation": [
        "The user selects Connect HubSpot in the application.",
        "Redirect the user to HubSpot's OAuth authorization URL with the client ID, redirect URI, required scopes and state parameter.",
        "The user signs in to HubSpot and grants the requested permissions.",
        "HubSpot redirects the user to the registered callback URI with an authorization code.",
        "Validate the state parameter when HubSpot redirects the user.",
        "Exchange the authorization code for access and refresh tokens using HubSpot's token endpoint.",
        "Store tokens securely and handle token refresh and revocation.",
        "Use the connected account to make authorised HubSpot API requests.",
    ],
    "verification": [
        "Check that the HubSpot application is configured correctly and the OAuth redirect URI matches.",
        "Confirm that the requested scopes are available and appropriate for the intended integration.",
        "Check whether the app requires additional review or distribution requirements for its intended use.",
        "For marketplace distribution, review HubSpot's current app marketplace requirements.",
        "Confirm that the HubSpot account and user have the necessary permissions for the requested CRM operations.",
        "Approval waiting time depends on the applicable review process and is not guaranteed.",
    ],
    "troubleshooting": [
        "Redirect URI mismatch: compare the registered URI with the callback exactly.",
        "Invalid scope: check the requested scopes against HubSpot's supported OAuth permissions.",
        "Access denied: verify that the user has access to the HubSpot account and requested resources.",
        "Invalid client credentials: check the OAuth client ID and client secret.",
        "Token exchange failure: check the authorization code, client credentials and redirect URI.",
        "Refresh-token failure: check token expiry, revocation and refresh-token handling.",
        "API permission error: confirm that the connected user has the required HubSpot permissions.",
        "API error: verify the endpoint, request format and applicable API limits.",
    ],
    "sources": [
        ("HubSpot OAuth documentation",
         "[https://developers.hubspot.com/docs/apps/developer-platform/build-apps/authentication/oauth](https://developers.hubspot.com/docs/apps/developer-platform/build-apps/authentication/oauth)"),
        ("HubSpot API authentication",
         "[https://developers.hubspot.com/docs/api/overview](https://developers.hubspot.com/docs/api/overview)"),
        ("HubSpot CRM API",
         "[https://developers.hubspot.com/docs/api-reference/crm-overview](https://developers.hubspot.com/docs/api-reference/crm-overview)"),
        ("HubSpot OAuth scopes",
         "[https://developers.hubspot.com/docs/apps/developer-platform/build-apps/authentication/scopes](https://developers.hubspot.com/docs/apps/developer-platform/build-apps/authentication/scopes)"),
        ("HubSpot developer documentation",
         "[https://developers.hubspot.com/](https://developers.hubspot.com/)"),
    ],
    "note": (
        "Curated starter guide. Re-check current provider documentation before "
        "implementation. Estimates are illustrative, not guaranteed."
    ),
}