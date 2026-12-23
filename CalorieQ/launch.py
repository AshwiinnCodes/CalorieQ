"""Start CalorieQ on this computer and open its web interface."""
import os
import sys
import threading
import webbrowser
from pathlib import Path


def main():
    os.chdir(Path(__file__).resolve().parent)

    from werkzeug.serving import make_server
    import app as calorieq

    calorieq.load_model_and_data()
    if calorieq.model is None or not calorieq.class_indices:
        print("ERROR: CalorieQ could not load the model or class labels.")
        return 1

    host, port = "127.0.0.1", 5000
    try:
        server = make_server(host, port, calorieq.app, threaded=True)
    except (OSError, SystemExit):
        print("ERROR: Port 5000 is unavailable. Close the other server and retry.")
        return 1

    url = f"http://{host}:{port}"
    print(f"CalorieQ is ready: {url}", flush=True)
    print("Press Ctrl+C to stop the server.", flush=True)
    threading.Timer(0.5, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
