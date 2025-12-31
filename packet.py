import struct
import socket

class Packet:
    def __init__(self, raw_data: bytes):
        self.raw_data = raw_data
        self._parse_ip()
        self._parse_transport()

    def _parse_ip(self):
        iph = struct.unpack("!BBHHHBBH4s4s", self.raw_data[:20])

        version_ihl = iph[0]
        self.version = version_ihl >> 4
        self.ihl = version_ihl & 0xF
        self.ip_header_length = self.ihl * 4

        self.protocol = iph[6]
        self.src_ip = socket.inet_ntoa(iph[8])
        self.dst_ip = socket.inet_ntoa(iph[9])

    def _parse_transport(self):
        offset = self.ip_header_length

        # TCP
        if self.protocol == 6:
            tcph = struct.unpack(
                "!HHLLBBHHH",
                self.raw_data[offset:offset + 20]
            )

            self.src_port = tcph[0]
            self.dst_port = tcph[1]
            self.proto_name = "TCP"

        # UDP
        elif self.protocol == 17:
            udph = struct.unpack(
                "!HHHH",
                self.raw_data[offset:offset + 8]
            )

            self.src_port = udph[0]
            self.dst_port = udph[1]
            self.proto_name = "UDP"

        else:
            self.proto_name = "OTHER"
            self.src_port = None
            self.dst_port = None
