import yaml

class FirewallConfig:
    def __init__(self, name, version, default_action, rules):
        self.name = name
        self.version = version
        self.default_action = default_action
        self.rules = rules


class FirewallRule:
    def __init__(self, rule_dict):
        self.id = rule_dict["id"]
        self.priority = rule_dict["priority"]
        self.action = rule_dict["action"]
        self.protocol = rule_dict.get("protocol")

        self.src_ip = rule_dict.get("source", {}).get("ip")
        self.dst_port = rule_dict.get("destination", {}).get("port")


def load_config(path: str) -> FirewallConfig:
    with open(path, "r") as f:
        raw = yaml.safe_load(f)

    fw = raw["firewall"]

    rules = [FirewallRule(r) for r in fw["rules"]]

    return FirewallConfig(
        name=fw["name"],
        version=fw["version"],
        default_action=fw["default_action"],
        rules=rules
    )
