"""
Simple Email UDF - Send Email via MS Graph API with Service Principal

Prerequisites:
- Azure AD App with Mail.Send (Application) permission + Admin Consent
"""

import fabric.functions as fn
import requests

udf = fn.UserDataFunctions()


@udf.function()
def send_email(
    tenantid: str,
    clientid: str,
    clientsecret: str,
    senderemail: str,
    recipients: str,
    subject: str,
    body: str,
    ishtml: bool = True
) -> str:
    """
    Send an email via MS Graph API.

    Args:
        tenantid: Azure AD tenant ID
        clientid: Service Principal app ID
        clientsecret: Service Principal secret
        senderemail: Sender mailbox address
        recipients: Comma-separated recipient email addresses
        subject: Email subject
        body: Email body (HTML or plain text)
        ishtml: True for HTML, False for plain text

    Returns:
        Status message
    """
    recipientlist = [r.strip() for r in recipients.split(",") if r.strip()]

    # Get access token
    tokenresponse = requests.post(
        f"https://login.microsoftonline.com/{tenantid}/oauth2/v2.0/token",
        data={
            "grant_type": "client_credentials",
            "client_id": clientid,
            "client_secret": clientsecret,
            "scope": "https://graph.microsoft.com/.default"
        }
    )
    tokenresponse.raise_for_status()
    accesstoken = tokenresponse.json()["access_token"]

    # Send email
    response = requests.post(
        f"https://graph.microsoft.com/v1.0/users/{senderemail}/sendMail",
        headers={
            "Authorization": f"Bearer {accesstoken}",
            "Content-Type": "application/json"
        },
        json={
            "message": {
                "subject": subject,
                "body": {
                    "contentType": "HTML" if ishtml else "Text",
                    "content": body
                },
                "toRecipients": [
                    {"emailAddress": {"address": email}} for email in recipientlist
                ]
            }
        }
    )

    if response.status_code == 202:
        return f"Email sent to {len(recipientlist)} recipient(s)"
    else:
        raise Exception(f"Failed: {response.status_code} - {response.text}")
