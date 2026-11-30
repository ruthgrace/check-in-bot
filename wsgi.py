import ssl
import socket
import logging
from datetime import datetime
from slack_bolt.adapter.flask import SlackRequestHandler
from flask import Flask, request
from app import app as bolt_app, get_workspace_info, register_home_tab_handlers

def check_ssl_cert(hostname="check-in-bot.ruthgracewong.com", port=443):
    """Check SSL cert validity on startup via network connection"""
    try:
        ctx = ssl.create_default_context()
        with ctx.wrap_socket(socket.socket(), server_hostname=hostname) as s:
            s.settimeout(5)
            s.connect((hostname, port))
            cert = s.getpeercert()
            expiry = datetime.strptime(cert['notAfter'], '%b %d %H:%M:%S %Y %Z')
            days_left = (expiry - datetime.utcnow()).days
            if days_left < 7:
                logging.warning(f"SSL cert for {hostname} expires in {days_left} days ({expiry})")
            else:
                logging.info(f"SSL cert for {hostname} valid for {days_left} days (expires {expiry})")
    except Exception as e:
        logging.error(f"SSL cert check failed for {hostname}: {e}")

check_ssl_cert()

# Initialize Flask app
flask_app = Flask(__name__)

# Add the app instance to make workspace_info accessible
bolt_app.get_workspace_info = get_workspace_info

# Register home tab handlers
register_home_tab_handlers(bolt_app)

# Create handler for Slack requests
handler = SlackRequestHandler(bolt_app)

@flask_app.route("/slack/events", methods=["POST"])
def slack_events():
    return handler.handle(request)

# For Gunicorn
application = flask_app

if __name__ == "__main__":
    flask_app.run(port=3000)