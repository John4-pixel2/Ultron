"""
Health Check Server

This module provides a simple HTTP server to expose collected metrics.
"""

import json
from http.server import BaseHTTPRequestHandler, HTTPServer

from .metrics_manager import metrics_manager


class HealthCheckHandler(BaseHTTPRequestHandler):
    """
    A request handler that returns collected metrics as a JSON response.
    """

    def do_GET(self):
        """
        Handles GET requests and returns all collected metrics.
        """
        if self.path == "/metrics":
            self.send_response(200)
            self.send_header("Content-type", "application/json")
            self.end_headers()
            serializable_metrics = {}
            for name, measurements in metrics_manager.metrics.items():
                serializable_metrics[name] = [
                    {
                        "value": m.value,
                        "timestamp": m.timestamp.isoformat(),
                        "tags": m.tags,
                    }
                    for m in measurements
                ]
            self.wfile.write(json.dumps(serializable_metrics).encode("utf-8"))
        else:
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b"Not Found")


def run_health_check_server(port: int = 8080):
    """
    Runs the health check server on the specified port.
    """
    server_address = ("", port)
    httpd = HTTPServer(server_address, HealthCheckHandler)
    print(f"Health check server running on port {port}...")
    httpd.serve_forever()


if __name__ == "__main__":
    run_health_check_server()
