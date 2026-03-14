from __future__ import annotations

import mimetypes
import smtplib
from email.message import EmailMessage
from pathlib import Path
from typing import Iterable, List



def send_email(
    smtp_host: str,
    smtp_port: int,
    sender: str,
    password: str,
    recipients: List[str],
    subject: str,
    body: str,
    attachments: Iterable[Path],
    use_tls: bool = True,
) -> None:
    msg = EmailMessage()
    msg["From"] = sender
    msg["To"] = ", ".join(recipients)
    msg["Subject"] = subject
    msg.set_content(body)

    for path in attachments:
        mime_type, _ = mimetypes.guess_type(path.name)
        maintype, subtype = (mime_type.split("/", 1) if mime_type else ("application", "octet-stream"))
        with path.open("rb") as f:
            msg.add_attachment(f.read(), maintype=maintype, subtype=subtype, filename=path.name)

    with smtplib.SMTP(smtp_host, smtp_port, timeout=20) as server:
        if use_tls:
            server.starttls()
        server.login(sender, password)
        server.send_message(msg)
