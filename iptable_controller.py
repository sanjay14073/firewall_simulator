import subprocess

CHAIN = "PY_FIREWALL"

class IPTablesController:

    @staticmethod
    def drop(protocol, src_ip=None, dst_port=None):
        cmd = ["iptables", "-A", CHAIN]

        if protocol:
            cmd += ["-p", protocol.lower()]

        if src_ip:
            cmd += ["-s", src_ip]

        if dst_port:
            cmd += ["--dport", str(dst_port)]

        cmd += ["-j", "DROP"]

        subprocess.run(cmd, check=True)

    @staticmethod
    def flush():
        subprocess.run(["iptables", "-F", CHAIN], check=True)
