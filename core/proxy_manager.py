"""
Proxy Manager - Residential rotating proxy parsing and configuration.
Handles ip:port:username:password format for Playwright browser automation.
"""


class ProxyManager:
    """Manages proxy configuration for Playwright browser instances."""

    def __init__(self, proxy_string: str = ""):
        """
        Initialize with proxy string in ip:port:username:password format.

        Args:
            proxy_string: Proxy in format 'ip:port:username:password'
        """
        self.raw = proxy_string.strip()
        self.host = ""
        self.port = ""
        self.username = ""
        self.password = ""
        self._is_valid = False

        if self.raw:
            self._parse()

    def _parse(self):
        """Parse the proxy string into components."""
        try:
            # Split with maxsplit=3 to handle passwords containing colons
            parts = self.raw.split(":", 3)

            if len(parts) < 2:
                self._is_valid = False
                return

            self.host = parts[0].strip()
            self.port = parts[1].strip()

            # Validate port is numeric
            if not self.port.isdigit():
                self._is_valid = False
                return

            # Username and password are optional for some proxy types
            # but required for residential rotating proxies
            if len(parts) >= 3:
                self.username = parts[2].strip()
            if len(parts) >= 4:
                self.password = parts[3].strip()

            # Basic validation
            if not self.host or not self.port:
                self._is_valid = False
                return

            self._is_valid = True

        except Exception:
            self._is_valid = False

    def is_valid(self) -> bool:
        """Check if the proxy configuration is valid."""
        return self._is_valid

    def get_playwright_proxy(self) -> dict | None:
        """
        Return proxy config dict in Playwright's expected format.

        Returns:
            Dict with 'server', 'username', 'password' keys, or None if invalid.
        """
        if not self._is_valid:
            return None

        proxy_config = {
            "server": f"http://{self.host}:{self.port}"
        }

        if self.username:
            proxy_config["username"] = self.username
        if self.password:
            proxy_config["password"] = self.password

        return proxy_config

    def get_display_string(self) -> str:
        """Return a safe display string (password masked)."""
        if not self._is_valid:
            return "Invalid proxy"

        masked_pass = "*" * len(self.password) if self.password else ""
        return f"{self.host}:{self.port}:{self.username}:{masked_pass}"

    def validate(self) -> tuple[bool, str]:
        """
        Validate the proxy configuration and return status with message.

        Returns:
            Tuple of (is_valid, message)
        """
        if not self.raw:
            return False, "Proxy string is empty"

        if not self._is_valid:
            return False, "Invalid format. Expected: ip:port:username:password"

        if not self.host:
            return False, "Host/IP is missing"

        if not self.port or not self.port.isdigit():
            return False, "Port is invalid (must be numeric)"

        port_num = int(self.port)
        if port_num < 1 or port_num > 65535:
            return False, f"Port {port_num} is out of range (1-65535)"

        if not self.username:
            return False, "Username is missing"

        if not self.password:
            return False, "Password is missing"

        return True, "Proxy configuration is valid"

    def __str__(self):
        return self.get_display_string()

    def __repr__(self):
        return f"ProxyManager('{self.get_display_string()}')"
