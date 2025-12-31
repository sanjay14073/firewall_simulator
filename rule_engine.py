import ipaddress

class RuleEngine:
    def __init__(self, rules, default_action):
        self.rules = sorted(rules, key=lambda r: r.priority)
        self.default_action = default_action

    def evaluate(self, packet):
        for rule in self.rules:
            # Protocol check
            if rule.protocol and rule.protocol != packet.proto_name:
                continue

            # Source IP check
            if rule.src_ip:
                network = ipaddress.ip_network(rule.src_ip, strict=False)
                if ipaddress.ip_address(packet.src_ip) not in network:
                    continue

            # Destination port check
            if rule.dst_port:
                if packet.dst_port != rule.dst_port:
                    continue

            # Rule matched
            return rule.action, rule.id

        return self.default_action, "default"
