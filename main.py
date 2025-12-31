from intercept import InterceptSocket
from packet import Packet
from config_loader import load_config
from rule_engine import RuleEngine
from logger import get_logger
import sys
import platform
import os

def ensure_supported_environment(logger):
    """
    Raw-socket firewalls require native Linux.
    Docker Desktop (Windows/macOS) is NOT supported.
    """
    system = platform.system()

    if system != "Linux":
        logger.error(
            "Unsupported platform detected: %s. "
            "This firewall requires native Linux with raw socket support.",
            system
        )
        sys.exit(2)

    # Detect Docker Desktop / non-host Linux
    if os.path.exists("/.dockerenv"):
        logger.error(
            "Docker environment detected. "
            "Raw sockets + host networking are NOT supported on Docker Desktop.\n"
            "Run this firewall on native Linux or a Linux VM."
        )
        sys.exit(2)


def main():
    logger = get_logger()
    sock = None

    try:
        logger.info("Firewall starting")

        # 🔴 Fail fast if environment is unsupported
        ensure_supported_environment(logger)

        # 1. Create raw interception socket
        logger.info("Creating raw intercept socket")
        sock = InterceptSocket.create()
        logger.info("Intercept socket created successfully")

        # 2. Load firewall configuration
        config = load_config("rules.yaml")
        logger.info(
            "Configuration loaded | firewall=%s version=%s default_action=%s",
            config.name,
            config.version,
            config.default_action
        )

        engine = RuleEngine(config.rules, config.default_action)
        logger.info("Rule engine initialized with %d rules", len(config.rules))

        # 3. Main packet processing loop (BLOCKING)
        logger.info("Entering packet capture loop")

        while True:
            raw_data, addr = sock.recvfrom(65535)
            logger.debug("Packet received | bytes=%d", len(raw_data))

            try:
                packet = Packet(raw_data)
            except Exception as e:
                logger.warning("Malformed packet dropped | error=%s", e)
                continue

            logger.debug(
                "Parsed packet | proto=%s src=%s:%s dst=%s:%s",
                packet.proto_name,
                packet.src_ip,
                packet.src_port,
                packet.dst_ip,
                packet.dst_port
            )

            if packet.proto_name not in ("TCP", "UDP"):
                logger.debug(
                    "Non-TCP/UDP packet ignored | proto=%s src=%s dst=%s",
                    packet.proto_name,
                    packet.src_ip,
                    packet.dst_ip
                )
                continue

            action, rule_id = engine.evaluate(packet)

            logger.info(
                "Decision | action=%s rule=%s proto=%s src=%s:%s dst=%s:%s",
                action,
                rule_id,
                packet.proto_name,
                packet.src_ip,
                packet.src_port,
                packet.dst_ip,
                packet.dst_port
            )

    except KeyboardInterrupt:
        logger.info("Firewall shutting down gracefully (SIGINT)")

    except SystemExit:
        raise

    except Exception:
        logger.exception("Firewall crashed due to unexpected error")
        sys.exit(1)

    finally:
        if sock:
            InterceptSocket.cleanup(sock)
            logger.info("Intercept socket cleaned up")

        logger.info("Firewall exited")


if __name__ == "__main__":
    main()
