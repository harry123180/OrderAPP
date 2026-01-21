import socket


def get_local_ip():
    """Get the local network IP address"""
    try:
        # Create a socket and connect to an external address
        # This doesn't actually send data, but allows us to determine the local IP
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(('8.8.8.8', 80))
        local_ip = s.getsockname()[0]
        s.close()
        return local_ip
    except Exception:
        return '127.0.0.1'


def get_server_url(port=5000):
    """Get the full server URL for QR code generation"""
    ip = get_local_ip()
    return f'http://{ip}:{port}'
