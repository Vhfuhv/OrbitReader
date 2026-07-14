import socket
import threading
from contextlib import closing

from werkzeug.serving import make_server

from app import create_app


def _find_free_port():
    with closing(socket.socket(socket.AF_INET, socket.SOCK_STREAM)) as sock:
        sock.bind(('127.0.0.1', 0))
        return sock.getsockname()[1]


class FlaskServerThread(threading.Thread):
    def __init__(self, flask_app, port):
        super().__init__(daemon=True)
        self.server = make_server('127.0.0.1', port, flask_app)

    def run(self):
        self.server.serve_forever()

    def shutdown(self):
        self.server.shutdown()


def main():
    try:
        import webview
    except ImportError as exc:
        raise SystemExit(
            'pywebview is not installed. Run: pip install -r requirements.txt'
        ) from exc

    flask_app = create_app()
    port = _find_free_port()
    server = FlaskServerThread(flask_app, port)
    server.start()

    try:
        webview.create_window(
            'Orbit Reader',
            f'http://127.0.0.1:{port}',
            width=1280,
            height=860,
            min_size=(960, 640),
        )
        webview.start()
    finally:
        server.shutdown()


if __name__ == '__main__':
    main()
