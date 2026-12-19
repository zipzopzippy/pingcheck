import requests, subprocess, time, logging, smtplib, ssl
from datetime import datetime
from email.message import EmailMessage
from zoneinfo import ZoneInfo
from dataclasses import dataclass
from logging.handlers import RotatingFileHandler
from config import init_config, get_config

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s]: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[
        logging.StreamHandler(),
        RotatingFileHandler(
            "pingcheck.log",
            maxBytes=5 * 1024 * 1024,
            encoding="utf-8"
        ),
    ],
)


@dataclass
class Message:
    subject: str = ""
    content: str = ""


def ping(address: str):
    command = ["ping", "-c", "3", "-W", "2", address]
    try:
        result = subprocess.run(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except FileNotFoundError:
        raise RuntimeError("ping binary is missing")
    return result.returncode == 0

def create_message(success: bool, fail_timestamp: datetime):
    config = get_config()
    friendly_ts_fmt = "%-I:%M %p on %a %d/%m/%Y"
    now = datetime.now(ZoneInfo(config.tz))
    msg = Message()
    msg.subject = f"Internet Outage {"Resolved ✅" if success else "Detected ❌"}"
    msg.content = (f"Home Internet: outage {"resolved ✅" if success else "detected ❌"}\n"
                   f"Start Time: {fail_timestamp:{friendly_ts_fmt}}\n")

    if fail_timestamp is not None:
        total_s = int((now - fail_timestamp).total_seconds())
        h, r = divmod(total_s, 3600)
        m, s = divmod(r, 60)
        msg.content += (f"End Time: {now:{friendly_ts_fmt}}\n"
                        f"Duration: {h}h {m}m {s}s")
    return msg

def notify_discord(message: Message):
    webhook = get_config().webhook
    try:
        response = requests.post(webhook.url.get_secret_value(), json={"content": message.content}, timeout=5)
    except requests.RequestException as e:
        log.error("Webhook post failed: %s", e)

    status = response.status_code
    if status // 100 == 2:
        return
    if status // 100 == 4:
        log.error("Webhook post failed: Bad URL (%d)", status)
    if status // 100 == 5:
        log.error("Webhook post failed: Server Error (%d)", status)

def notify_email(message: Message):
    smtp = get_config().smtp

    email = EmailMessage()
    email["to"] = smtp.receiver
    email["from"] = smtp.sender
    email["subject"] = message.subject
    email.set_content(message.content)

    context = ssl.create_default_context()
    with smtplib.SMTP_SSL(smtp.host, smtp.port, context=context) as server:
        server.login(smtp.username, smtp.password.get_secret_value())
        server.send_message(email)

def alert(success: bool, fail_timestamp: datetime | None = None):
    config = get_config()
    if not config.webhook_enabled and not config.email_enabled: return
    alert_type = "success" if success else "failure"
    log.debug("%s notification(s) sending...", alert_type)
    msg = create_message(success, fail_timestamp)
    if config.webhook_enabled: notify_discord(msg)
    if config.email_enabled: notify_email(msg)
    log.info("%s notification(s) sent", alert_type)

def main():
    config = init_config()
    log.info(f"STARTED targeting '{config.ping_target}', repeating every {config.check_interval_seconds} seconds")

    ping_fail_state = False
    ping_fail_time = None
    while True:
        success = ping(config.ping_target)
        if success:
            log.info("ping successful")
            if ping_fail_state:
                alert(success, ping_fail_time)
                ping_fail_state = False
                ping_fail_time = None
        else:
            log.warning("ping failed")
            if not ping_fail_state:
                ping_fail_time = datetime.now(ZoneInfo(config.tz))
                alert(success, ping_fail_time)
                ping_fail_state = True
        time.sleep(config.check_interval_seconds)

if __name__ == "__main__":
    log = logging.getLogger(__name__)
    try:
        main()
    except KeyboardInterrupt:
        log.info("Keyboard Interupt detected, shutting down...")
