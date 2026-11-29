#!/usr/bin/env python3
"""Simple TCP connect port scanner for learning purposes.

ONLY scan your own computer or systems you have written permission to test.
Scanning other people's systems without permission is illegal in many places.

Usage:
    python port_scanner.py                      # scans localhost, ports 1-1024
    python port_scanner.py 127.0.0.1 -p 20-100
"""
import argparse
import socket
from concurrent.futures import ThreadPoolExecutor


def scan_port(host: str, port: int, timeout: float = 0.5):
    """Return (port, service_name) if the port accepts a TCP connection, else None."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(timeout)
        if s.connect_ex((host, port)) == 0:
            try:
                service = socket.getservbyport(port, "tcp")
            except OSError:
                service = "unknown"
            return port, service
    return None


def parse_range(text: str):
    start, _, end = text.partition("-")
    return int(start), int(end or start)


def main():
    parser = argparse.ArgumentParser(description="Simple TCP port scanner (learning tool).")
    parser.add_argument("host", nargs="?", default="127.0.0.1", help="target host (default: localhost)")
    parser.add_argument("-p", "--ports", default="1-1024", help="port or range, e.g. 20-100")
    args = parser.parse_args()

    first, last = parse_range(args.ports)
    if not (1 <= first <= last <= 65535):
        parser.error("ports must be between 1 and 65535")

    print(f"Scanning {args.host} ports {first}-{last} ...")
    with ThreadPoolExecutor(max_workers=100) as pool:
        results = pool.map(lambda p: scan_port(args.host, p), range(first, last + 1))
        open_ports = [r for r in results if r]

    if open_ports:
        for port, service in open_ports:
            print(f"  {port}/tcp open  {service}")
    else:
        print("  No open ports found in that range.")


if __name__ == "__main__":
    main()
