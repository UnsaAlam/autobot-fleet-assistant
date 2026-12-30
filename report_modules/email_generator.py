"""
Email Generator Module
Generates clean, premium, and professional HTML and text email summaries
for daily business operations in simple, concise business language.
"""

import pandas as pd

def generate_daily_business_summary_html(
    enquiries: int,
    bookings_confirmed: int,
    workshop_jobs: int,
    extensions: int,
    accidents: int,
    escalations: int,
    fleet_summary: dict,
    billing_summary: dict
) -> str:
    """
    Generate a beautifully styled, responsive HTML daily operations email report matching WhatsApp colors.
    """
    # Build concise text
    concise_summary = (
        f"Today: {enquiries} enquiries, {bookings_confirmed} bookings confirmed, "
        f"{workshop_jobs} workshop jobs scheduled, {extensions} payment extensions requested, "
        f"{accidents} accident case{'s' if accidents != 1 else ''} reported, "
        f"{escalations} urgent escalation{'s' if escalations != 1 else ''}."
    )
    
    html_content = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Daily Operations Summary | AutoBot</title>
    <style>
        body {{
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            background-color: #F0F2F5;
            color: #111B21;
            margin: 0;
            padding: 0;
            -webkit-font-smoothing: antialiased;
        }}
        .email-container {{
            max-width: 600px;
            margin: 30px auto;
            background-color: #FFFFFF;
            border-radius: 16px;
            overflow: hidden;
            box-shadow: 0 4px 20px rgba(0, 0, 0, 0.05);
            border: 1px solid #E2E8F0;
        }}
        .header {{
            background: linear-gradient(135deg, #008069 0%, #128C7E 100%);
            padding: 25px 35px;
            text-align: center;
            color: #FFFFFF;
        }}
        .header h1 {{
            margin: 0;
            font-size: 24px;
            font-weight: 800;
            letter-spacing: -0.5px;
        }}
        .header p {{
            margin: 5px 0 0 0;
            font-size: 13px;
            opacity: 0.9;
        }}
        .content {{
            padding: 35px;
        }}
        .greeting {{
            font-size: 17px;
            font-weight: 700;
            margin-top: 0;
            color: #111B21;
        }}
        .summary-box {{
            background-color: #E8F5E9;
            border-left: 4px solid #008069;
            border-radius: 4px;
            padding: 16px 20px;
            font-size: 15px;
            line-height: 1.6;
            color: #1b5e20;
            font-weight: 600;
            margin-bottom: 25px;
        }}
        .section-title {{
            font-size: 13px;
            font-weight: 700;
            margin-top: 25px;
            margin-bottom: 12px;
            color: #008069;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }}
        .data-table {{
            width: 100%;
            border-collapse: collapse;
            margin-bottom: 20px;
            background-color: #F8F9FA;
            border: 1px solid #E2E8F0;
            border-radius: 8px;
            overflow: hidden;
        }}
        .data-table td {{
            padding: 12px 16px;
            font-size: 14px;
            border-bottom: 1px solid #E2E8F0;
        }}
        .data-table tr:last-child td {{
            border-bottom: none;
        }}
        .label {{
            font-weight: 600;
            color: #54656F;
        }}
        .value {{
            color: #111B21;
            font-weight: 700;
            text-align: right;
        }}
        .footer {{
            background-color: #F0F2F5;
            padding: 20px 35px;
            text-align: center;
            border-top: 1px solid #E2E8F0;
        }}
        .footer p {{
            margin: 0;
            font-size: 11px;
            color: #8E8EA0;
            line-height: 1.5;
        }}
    </style>
</head>
<body>
    <div class="email-container">
        <div class="header">
            <h1>📊 AutoBot Operations Summary</h1>
            <p>Melbourne Head Office Operations Update</p>
        </div>
        <div class="content">
            <h2 class="greeting">Hi Manager,</h2>
            
            <div class="summary-box">
                “{concise_summary}”
            </div>
            
            <div class="section-title">Fleet Status Breakdown</div>
            <table class="data-table">
                <tr>
                    <td class="label">Total Fleet Vehicles</td>
                    <td class="value">{fleet_summary.get('total', 0)}</td>
                </tr>
                <tr>
                    <td class="label">Active / Rented Vehicles</td>
                    <td class="value">{fleet_summary.get('rented', 0)}</td>
                </tr>
                <tr>
                    <td class="label">Workshop / Maintenance</td>
                    <td class="value">{fleet_summary.get('maintenance', 0)}</td>
                </tr>
                <tr>
                    <td class="label">Available Vehicles</td>
                    <td class="value">{fleet_summary.get('available', 0)}</td>
                </tr>
            </table>

            <div class="section-title">Financial Summary</div>
            <table class="data-table">
                <tr>
                    <td class="label">Total Outstanding Balances</td>
                    <td class="value" style="color: #008069; font-size: 15px;">${billing_summary.get('total_due', 0.0):,.2f}</td>
                </tr>
                <tr>
                    <td class="label">Pending Payments Count</td>
                    <td class="value">{billing_summary.get('pending_count', 0)}</td>
                </tr>
            </table>
        </div>
        <div class="footer">
            <p>
                <strong>AutoBot Operations & Logistics</strong><br>
                Melbourne, Victoria, Australia 🇦🇺<br>
                Generated automatically from live workshop databases.
            </p>
        </div>
    </div>
</body>
</html>
"""
    return html_content


def generate_daily_business_summary_text(
    enquiries: int,
    bookings_confirmed: int,
    workshop_jobs: int,
    extensions: int,
    accidents: int,
    escalations: int,
    fleet_summary: dict,
    billing_summary: dict
) -> str:
    """
    Generate clean, concise plain text for the daily business operations email.
    """
    concise_summary = (
        f"Today: {enquiries} enquiries, {bookings_confirmed} bookings confirmed, "
        f"{workshop_jobs} workshop jobs scheduled, {extensions} payment extensions requested, "
        f"{accidents} accident case{'s' if accidents != 1 else ''} reported, "
        f"{escalations} urgent escalation{'s' if escalations != 1 else ''}."
    )
    
    text_content = f"""
Subject: AutoBot Daily Operations Summary - Melbourne

Hi Manager,

Here is the operations summary for today:

“{concise_summary}”

=== FLEET STATUS ===
* Total Fleet Size: {fleet_summary.get('total', 0)}
* Active / Rented: {fleet_summary.get('rented', 0)}
* Workshop / Maintenance: {fleet_summary.get('maintenance', 0)}
* Available: {fleet_summary.get('available', 0)}

=== BILLING & WORKSHOP ===
* Outstanding Balance: ${billing_summary.get('total_due', 0.0):,.2f}
* Pending Payments: {billing_summary.get('pending_count', 0)}

Best regards,

AutoBot Operations Team
Melbourne, Victoria, Australia 🇦🇺
"""
    return text_content.strip()


def send_daily_summary_email(
    sender_email: str,
    sender_password: str,
    receiver_email: str,
    smtp_server: str,
    smtp_port: int,
    html_content: str,
    text_content: str
):
    """
    Send the daily operations email dynamically using SMTP.
    """
    import smtplib
    from email.mime.multipart import MIMEMultipart
    from email.mime.text import MIMEText

    msg = MIMEMultipart("alternative")
    msg["Subject"] = "AutoBot Daily Operations Summary - Melbourne"
    msg["From"] = sender_email
    msg["To"] = receiver_email

    # Record the MIME types of both parts - text/plain and text/html.
    part1 = MIMEText(text_content, "plain")
    part2 = MIMEText(html_content, "html")

    # Attach parts into message container.
    msg.attach(part1)
    msg.attach(part2)

    # Establish secure connection and send
    with smtplib.SMTP(smtp_server, smtp_port) as server:
        server.starttls()
        server.login(sender_email, sender_password)
        server.sendmail(sender_email, receiver_email, msg.as_string())
