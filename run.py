"""Start the app and open it in the browser."""

import argparse
import threading
import webbrowser

import uvicorn

from app.main import create_app

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8030)
    parser.add_argument("--no-browser", action="store_true")
    options = parser.parse_args()
    address = f"http://127.0.0.1:{options.port}"
    if not options.no_browser:
        threading.Timer(1.5, webbrowser.open, [address]).start()
    print(f"\n  Disease Prediction System: {address}\n  Close this window to stop it.\n", flush=True)
    # Only this computer can open the app.
    uvicorn.run(create_app(), host="127.0.0.1", port=options.port, log_level="warning")
