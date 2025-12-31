import socket
import os
import sys

class InterceptSocket:
    @staticmethod
    def get_local_ip():
        """
        Returns the active local IP address.
        Works on both Linux and Windows.
        """
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            s.connect(("8.8.8.8", 80))
            ip = s.getsockname()[0]
        except Exception:
            ip = "127.0.0.1"
        finally:
            s.close()
        return ip

    @staticmethod
    def _check_privileges():
        """
        Raw sockets require elevated privileges.
        """
        if os.name == "nt":
            import ctypes
            if not ctypes.windll.shell32.IsUserAnAdmin():
                raise PermissionError(
                    "Administrator privileges required on Windows"
                )
        else:
            if os.geteuid() != 0:
                raise PermissionError(
                    "Root privileges required on Linux"
                )

    @staticmethod
    def create():
        # 1. Privilege check
        InterceptSocket._check_privileges()

        host = InterceptSocket.get_local_ip()

        # 2. Create raw socket
        s = socket.socket(
            socket.AF_INET,
            socket.SOCK_RAW,
            socket.IPPROTO_IP
        )

        # 3. Bind correctly per OS
        if os.name == "nt":
            # Windows requires binding to a specific interface
            s.bind((host, 0))
        else:
            # Linux allows wildcard bind
            s.bind(("0.0.0.0", 0))

        # 4. Include IP headers
        s.setsockopt(socket.IPPROTO_IP, socket.IP_HDRINCL, 1)

        # 5. Enable promiscuous mode (Windows only)
        if os.name == "nt":
            s.ioctl(socket.SIO_RCVALL, socket.RCVALL_ON)

        return s

    @staticmethod
    def cleanup(sock):
        """
        Cleanup socket state (important on Windows).
        """
        if os.name == "nt":
            sock.ioctl(socket.SIO_RCVALL, socket.RCVALL_OFF)
        sock.close()
