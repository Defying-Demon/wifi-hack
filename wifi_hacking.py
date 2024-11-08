#!/usr/bin/env python3
"""
Network Security Testing Tool
Author: defyingdemonprogram
Purpose: Educational and authorized security testing only

LEGAL WARNING: Unauthorized network access is illegal.
Only use on networks you own or have explicit written permission to test.
"""

import os
import re
import sys
import subprocess
import logging
import atexit
import signal
from pathlib import Path
from typing import Optional, List, Dict, Callable
from dataclasses import dataclass


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('security_test.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)


@dataclass
class NetworkInterface:
    """Manages network interface state."""
    name: str
    monitor_mode: bool = False
    
    @property
    def monitor_name(self) -> str:
        """Returns the monitor mode interface name."""
        return f"{self.name}mon"


class SecurityToolError(Exception):
    """Base exception for security tool errors."""
    pass


class InterfaceManager:
    """Manages network interface operations."""
    
    def __init__(self):
        self.current_interface: Optional[NetworkInterface] = None
        atexit.register(self.cleanup)
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
    
    def _signal_handler(self, sig: int, frame) -> None:
        """Handle interrupt signals gracefully."""
        logger.info(f"Received signal {sig}. Exiting gracefully...")
        self.cleanup()
        sys.exit(0)
    
    def cleanup(self) -> None:
        """Restore network interface to managed mode."""
        if self.current_interface and self.current_interface.monitor_mode:
            logger.info(f"Cleaning up: Stopping monitor mode on {self.current_interface.monitor_name}")
            try:
                self.stop_monitor_mode(self.current_interface.name)
                logger.info("Cleanup completed successfully")
                print("Network interface restored to default state.")
            except Exception as e:
                logger.error(f"Error during cleanup: {e}")
    
    @staticmethod
    def is_valid_interface(interface: str) -> bool:
        """Check if the network interface exists."""
        try:
            result = subprocess.run(
                ["iwconfig"],
                capture_output=True,
                text=True,
                timeout=10
            )
            return interface in result.stdout
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
            return False
    
    def start_monitor_mode(self, interface: str) -> None:
        """Enable monitor mode on the specified interface."""
        if not self.is_valid_interface(interface):
            raise SecurityToolError(f"Invalid interface: {interface}")
        
        logger.info(f"Starting monitor mode on {interface}")
        try:
            CommandRunner.run(["airmon-ng", "start", interface], "start monitor mode")
            CommandRunner.run(["airmon-ng", "check", "kill"], "kill interfering processes")
            
            self.current_interface = NetworkInterface(interface, monitor_mode=True)
            logger.info("Monitor mode started successfully")
            print(f"Monitor mode started successfully on {self.current_interface.monitor_name}")
        except Exception as e:
            logger.error(f"Failed to start monitor mode: {e}")
            raise SecurityToolError("Failed to start monitor mode") from e
    
    def stop_monitor_mode(self, interface: str) -> None:
        """Disable monitor mode on the specified interface."""
        monitor_interface = f"{interface}mon"
        logger.info(f"Stopping monitor mode on {monitor_interface}")
        
        try:
            CommandRunner.run(["airmon-ng", "stop", monitor_interface], "stop monitor mode")
            CommandRunner.run(["service", "NetworkManager", "restart"], "restart NetworkManager")
            
            if self.current_interface:
                self.current_interface.monitor_mode = False
                self.current_interface = None
            
            logger.info("Monitor mode stopped successfully")
            print("Monitor mode stopped successfully")
        except Exception as e:
            logger.error(f"Failed to stop monitor mode: {e}")
            raise SecurityToolError("Failed to stop monitor mode") from e


class CommandRunner:
    """Utility class for running system commands."""
    
    @staticmethod
    def run(command: List[str], description: str, timeout: int = 3600, 
            capture_output: bool = True) -> subprocess.CompletedProcess:
        """Execute a subprocess with error handling."""
        try:
            logger.info(f"Running: {description}")
            result = subprocess.run(
                command,
                check=True,
                timeout=timeout,
                capture_output=capture_output,
                text=True
            )
            return result
        except subprocess.CalledProcessError as e:
            logger.error(f"Error running {description}: {e}")
            raise SecurityToolError(f"Command failed: {description}") from e
        except subprocess.TimeoutExpired:
            logger.error(f"{description} timed out after {timeout} seconds")
            raise SecurityToolError(f"Command timeout: {description}")


class Validator:
    """Input validation utilities."""
    
    @staticmethod
    def is_valid_bssid(bssid: str) -> bool:
        """Validate BSSID format (MAC address)."""
        pattern = r"^[0-9A-Fa-f]{2}(:[0-9A-Fa-f]{2}){5}$"
        return bool(re.match(pattern, bssid))
    
    @staticmethod
    def is_valid_port(port: str) -> bool:
        """Validate port number."""
        return port.isdigit() and 1 <= int(port) <= 65535
    
    @staticmethod
    def is_positive_integer(value: str) -> bool:
        """Check if string represents a positive integer."""
        return value.isdigit() and int(value) > 0
    
    @staticmethod
    def validate_file_exists(filepath: str) -> Path:
        """Validate that a file exists and return Path object."""
        path = Path(filepath)
        if not path.is_file():
            raise SecurityToolError(f"File does not exist: {filepath}")
        return path


class NetworkScanner:
    """Handles network scanning operations."""
    
    @staticmethod
    def scan_wireless_networks(interface: str) -> None:
        """Scan for wireless networks using airodump-ng."""
        if not InterfaceManager.is_valid_interface(interface):
            raise SecurityToolError(f"Invalid interface: {interface}")
        
        print(f"Scanning for networks on {interface}...")
        print("Press Ctrl+C to stop scanning.")
        
        try:
            CommandRunner.run(["airodump-ng", interface], "network scan", timeout=None)
        except KeyboardInterrupt:
            print("\nScan stopped by user")
        except SecurityToolError:
            print("Network scan failed")
    
    @staticmethod
    def scan_with_nmap(target: str) -> None:
        """Scan network using Nmap."""
        print(f"Scanning network with Nmap: {target}")
        try:
            CommandRunner.run(["nmap", "-sn", target], "Nmap scan", timeout=300)
        except SecurityToolError:
            print("Nmap scan failed")


class HandshakeCapture:
    """Handles WPA handshake capture operations."""
    
    @staticmethod
    def capture(interface: str, bssid: str, channel: str, 
                output_path: str, deauth_count: str) -> None:
        """Capture a WPA handshake."""
        # Validate inputs
        if not Validator.is_valid_bssid(bssid):
            raise SecurityToolError("Invalid BSSID format")
        if not channel.isdigit():
            raise SecurityToolError("Channel must be numeric")
        if not Validator.is_positive_integer(deauth_count):
            raise SecurityToolError("Deauth count must be positive integer")
        if not InterfaceManager.is_valid_interface(interface):
            raise SecurityToolError(f"Invalid interface: {interface}")
        
        # Create output directory
        output_dir = Path(output_path).parent
        output_dir.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"Capturing handshake from {bssid} on channel {channel}")
        print(f"Capturing handshake from BSSID: {bssid}")
        print(f"Channel: {channel}, Output: {output_path}")
        
        airodump_proc = None
        try:
            # Start airodump-ng to capture packets
            airodump_proc = subprocess.Popen(
                ["airodump-ng", interface, "--bssid", bssid, "-c", channel, "-w", output_path],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            
            # Send deauth packets to force handshake
            print(f"Sending {deauth_count} deauth packets...")
            CommandRunner.run(
                ["aireplay-ng", "-0", deauth_count, "-a", bssid, interface],
                "send deauth packets"
            )
            
            input("\nPress Enter to stop capturing...")
            
        except KeyboardInterrupt:
            print("\nHandshake capture interrupted by user")
        except SecurityToolError as e:
            print(f"Handshake capture failed: {e}")
        finally:
            if airodump_proc:
                airodump_proc.terminate()
                try:
                    airodump_proc.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    airodump_proc.kill()
                    logger.warning("Airodump-ng process forcefully terminated")


class PasswordCracker:
    """Handles password cracking operations."""
    
    @staticmethod
    def crack_with_wordlist(handshake_path: str, wordlist_path: str) -> None:
        """Crack WPA handshake using a wordlist."""
        handshake = Validator.validate_file_exists(handshake_path)
        wordlist = Validator.validate_file_exists(wordlist_path)
        
        print(f"Cracking handshake: {handshake}")
        print(f"Using wordlist: {wordlist}")
        
        try:
            CommandRunner.run(
                ["aircrack-ng", "-w", str(wordlist), str(handshake)],
                "crack handshake with wordlist"
            )
        except SecurityToolError:
            print("Failed to crack handshake")
    
    @staticmethod
    def crack_without_wordlist(handshake_path: str, essid: str) -> None:
        """Crack WPA handshake without a wordlist (brute force)."""
        handshake = Validator.validate_file_exists(handshake_path)
        
        print(f"Cracking handshake: {handshake}")
        print(f"ESSID: {essid}")
        
        try:
            CommandRunner.run(
                ["aircrack-ng", "-e", essid, str(handshake)],
                "crack handshake without wordlist"
            )
        except SecurityToolError:
            print("Failed to crack handshake")
    
    @staticmethod
    def create_wordlist(min_len: int, max_len: int, 
                       chars: str, output_path: str) -> None:
        """Generate a wordlist using crunch."""
        if min_len > max_len or min_len <= 0:
            raise SecurityToolError("Invalid length parameters")
        
        output_dir = Path(output_path).parent
        output_dir.mkdir(parents=True, exist_ok=True)
        
        print(f"Creating wordlist: length {min_len}-{max_len}")
        print(f"Characters: {chars}")
        print(f"Output: {output_path}")
        
        try:
            CommandRunner.run(
                ["crunch", str(min_len), str(max_len), chars, "-o", output_path],
                "create wordlist"
            )
        except SecurityToolError:
            print("Failed to create wordlist")


class SecurityTools:
    """Collection of various security testing tools."""
    
    @staticmethod
    def install_tools() -> None:
        """Install required security tools."""
        print("\nInstalling Required Tools...")
        tools = [
            "aircrack-ng", "crunch", "xterm", "wordlists", "reaver",
            "pixiewps", "bully", "wifite", "nmap", "hydra",
            "nikto", "netcat-traditional", "gobuster", "sqlmap"
        ]
        
        for tool in tools:
            try:
                # Check if tool is already installed
                result = subprocess.run(
                    ["which", tool],
                    capture_output=True,
                    text=True
                )
                
                if result.returncode == 0:
                    print(f"✓ {tool} is already installed")
                    continue
                
                print(f"Installing {tool}...")
                CommandRunner.run(
                    ["apt-get", "install", "-y", tool],
                    f"install {tool}"
                )
                print(f"✓ {tool} installed successfully")
                
            except SecurityToolError:
                logger.warning(f"Failed to install {tool}")
                print(f"✗ Failed to install {tool}")
    
    @staticmethod
    def wps_attack(interface: str, bssid: str) -> None:
        """Perform WPS attack using reaver."""
        if not InterfaceManager.is_valid_interface(interface):
            raise SecurityToolError(f"Invalid interface: {interface}")
        if not Validator.is_valid_bssid(bssid):
            raise SecurityToolError("Invalid BSSID")
        
        print(f"Performing WPS attack on {bssid}...")
        try:
            CommandRunner.run(
                ["reaver", "-i", interface, "-b", bssid, "-vv"],
                "WPS attack",
                timeout=None
            )
        except SecurityToolError:
            print("WPS attack failed")
    
    @staticmethod
    def brute_force_ssh(target: str, username: str, password_file: str) -> None:
        """Perform SSH brute-force using Hydra."""
        Validator.validate_file_exists(password_file)
        
        print(f"Brute-forcing SSH on {target}")
        print(f"Username: {username}")
        
        try:
            CommandRunner.run(
                ["hydra", "-l", username, "-P", password_file, target, "ssh"],
                "brute-force SSH"
            )
        except SecurityToolError:
            print("Brute-force attack failed")
    
    @staticmethod
    def scan_web_server(target_url: str) -> None:
        """Scan web server using Nikto."""
        print(f"Scanning web server: {target_url}")
        try:
            CommandRunner.run(["nikto", "-h", target_url], "Nikto scan")
        except SecurityToolError:
            print("Nikto scan failed")
    
    @staticmethod
    def netcat_listen(port: str) -> None:
        """Listen on a port using Netcat."""
        if not Validator.is_valid_port(port):
            raise SecurityToolError("Invalid port (must be 1-65535)")
        
        print(f"Listening on port {port} with Netcat...")
        try:
            CommandRunner.run(["nc", "-lvnp", port], "Netcat listen", timeout=None)
        except SecurityToolError:
            print("Netcat listen failed")
    
    @staticmethod
    def directory_bruteforce(target_url: str) -> None:
        """Brute-force directories using Gobuster."""
        wordlist = "/usr/share/wordlists/dirbuster/directory-list-2.3-medium.txt"
        Validator.validate_file_exists(wordlist)
        
        print(f"Brute-forcing directories on {target_url}")
        try:
            CommandRunner.run(
                ["gobuster", "dir", "-u", target_url, "-w", wordlist],
                "directory brute-force"
            )
        except SecurityToolError:
            print("Directory brute-force failed")
    
    @staticmethod
    def sql_injection(target_url: str) -> None:
        """Perform SQL injection using SQLMap."""
        print(f"Testing SQL injection on {target_url}")
        try:
            CommandRunner.run(
                ["sqlmap", "-u", target_url, "--batch", "--risk=1", "--level=1"],
                "SQL injection test"
            )
        except SecurityToolError:
            print("SQL injection test failed")


class MenuSystem:
    """Handles user interface and menu system."""
    
    def __init__(self):
        self.interface_manager = InterfaceManager()
        self.running = True
    
    @staticmethod
    def print_banner() -> None:
        """Display application banner."""
        print("""
╔════════════════════════════════════════════════════════════════════════╗
║                                                                        ║
║   ███████╗███████╗ ██████╗██╗   ██╗██████╗ ██╗████████╗██╗   ██╗    ║
║   ██╔════╝██╔════╝██╔════╝██║   ██║██╔══██╗██║╚══██╔══╝╚██╗ ██╔╝    ║
║   ███████╗█████╗  ██║     ██║   ██║██████╔╝██║   ██║    ╚████╔╝     ║
║   ╚════██║██╔══╝  ██║     ██║   ██║██╔══██╗██║   ██║     ╚██╔╝      ║
║   ███████║███████╗╚██████╗╚██████╔╝██║  ██║██║   ██║      ██║       ║
║   ╚══════╝╚══════╝ ╚═════╝ ╚═════╝ ╚═╝  ╚═╝╚═╝   ╚═╝      ╚═╝       ║
║                                                                        ║
║              Network Security Testing Framework v3.0                   ║
║                                                                        ║
╚════════════════════════════════════════════════════════════════════════╝

        Author: defyingdemonprogram (@RealSanjeev)
        Purpose: Educational and Authorized Security Testing
        """)
    
    @staticmethod
    def print_warning() -> None:
        """Display ethical use warning."""
        print("""
╔════════════════════════════════════════════════════════════════════════╗
║                           ⚠️  LEGAL WARNING ⚠️                          ║
╠════════════════════════════════════════════════════════════════════════╣
║                                                                        ║
║  This tool is for EDUCATIONAL and AUTHORIZED security testing only.   ║
║                                                                        ║
║  Unauthorized access to computer systems is ILLEGAL and may result    ║
║  in criminal prosecution under applicable laws including:              ║
║    • Computer Fraud and Abuse Act (CFAA)                              ║
║    • Electronic Communications Privacy Act (ECPA)                      ║
║    • Your local cybercrime legislation                                 ║
║                                                                        ║
║  You MUST have explicit written permission from the network owner      ║
║  before conducting any security tests.                                 ║
║                                                                        ║
║  The author assumes NO LIABILITY for misuse of this tool.             ║
║                                                                        ║
╚════════════════════════════════════════════════════════════════════════╝
        """)
        try:
            input("Press Enter to acknowledge and continue...")
        except KeyboardInterrupt:
            print("\nExiting...")
            sys.exit(0)
    
    @staticmethod
    def print_menu() -> None:
        """Display main menu options."""
        print("""
╔════════════════════════════════════════════════════════════════════════╗
║                              MAIN MENU                                 ║
╠════════════════════════════════════════════════════════════════════════╣
║                                                                        ║
║  WIRELESS OPERATIONS:                                                  ║
║    1) Start monitor mode                                              ║
║    2) Stop monitor mode                                               ║
║    3) Scan wireless networks                                          ║
║    4) Capture WPA handshake                                           ║
║    5) Perform WPS attack                                              ║
║                                                                        ║
║  PASSWORD CRACKING:                                                    ║
║    6) Crack handshake (rockyou.txt)                                   ║
║    7) Crack handshake (custom wordlist)                               ║
║    8) Crack handshake (brute force)                                   ║
║    9) Create custom wordlist                                          ║
║                                                                        ║
║  NETWORK SCANNING:                                                     ║
║   10) Scan network with Nmap                                          ║
║   11) Scan web server with Nikto                                      ║
║   12) Brute-force directories (Gobuster)                              ║
║                                                                        ║
║  EXPLOITATION:                                                         ║
║   13) Brute-force SSH login (Hydra)                                   ║
║   14) Test SQL injection (SQLMap)                                     ║
║   15) Listen with Netcat                                              ║
║                                                                        ║
║  UTILITIES:                                                            ║
║   16) Install required tools                                          ║
║                                                                        ║
║    0) Exit                                                            ║
║                                                                        ║
╚════════════════════════════════════════════════════════════════════════╝
        """)
    
    def get_input(self, prompt: str, validator: Optional[Callable] = None) -> str:
        """Get and optionally validate user input."""
        while True:
            try:
                value = input(prompt).strip()
                if not value:
                    print("❌ Input cannot be empty")
                    continue
                if validator and not validator(value):
                    print("❌ Invalid input format")
                    continue
                return value
            except KeyboardInterrupt:
                print("\n⚠️  Input cancelled")
                raise
    
    def handle_choice(self, choice: str) -> None:
        """Handle menu selection."""
        handlers: Dict[str, Callable] = {
            '1': self.start_monitor,
            '2': self.stop_monitor,
            '3': self.scan_networks,
            '4': self.capture_handshake,
            '5': self.wps_attack,
            '6': self.crack_rockyou,
            '7': self.crack_custom,
            '8': self.crack_bruteforce,
            '9': self.create_wordlist,
            '10': self.nmap_scan,
            '11': self.nikto_scan,
            '12': self.gobuster_scan,
            '13': self.hydra_attack,
            '14': self.sqlmap_test,
            '15': self.netcat_listen,
            '16': self.install_tools,
            '0': self.exit_program
        }
        
        handler = handlers.get(choice)
        if handler:
            try:
                handler()
            except SecurityToolError as e:
                print(f"❌ Error: {e}")
            except KeyboardInterrupt:
                print("\n⚠️  Operation cancelled by user")
            except Exception as e:
                logger.error(f"Unexpected error: {e}", exc_info=True)
                print(f"❌ Unexpected error: {e}")
        else:
            print("❌ Invalid choice. Please try again.")
    
    # Menu handler methods
    def start_monitor(self) -> None:
        interface = self.get_input("Enter interface name: ")
        self.interface_manager.start_monitor_mode(interface)
    
    def stop_monitor(self) -> None:
        interface = self.get_input("Enter interface name: ")
        self.interface_manager.stop_monitor_mode(interface)
    
    def scan_networks(self) -> None:
        interface = self.get_input("Enter interface name: ")
        NetworkScanner.scan_wireless_networks(interface)
    
    def capture_handshake(self) -> None:
        interface = self.get_input("Enter interface name: ")
        bssid = self.get_input("Enter target BSSID: ", Validator.is_valid_bssid)
        channel = self.get_input("Enter channel: ")
        output = self.get_input("Enter output file path: ")
        packets = self.get_input("Enter deauth packet count: ", Validator.is_positive_integer)
        HandshakeCapture.capture(interface, bssid, channel, output, packets)
    
    def wps_attack(self) -> None:
        interface = self.get_input("Enter interface name: ")
        bssid = self.get_input("Enter target BSSID: ", Validator.is_valid_bssid)
        SecurityTools.wps_attack(interface, bssid)
    
    def crack_rockyou(self) -> None:
        handshake = self.get_input("Enter handshake file path: ")
        wordlist = "/usr/share/wordlists/rockyou.txt"
        PasswordCracker.crack_with_wordlist(handshake, wordlist)
    
    def crack_custom(self) -> None:
        handshake = self.get_input("Enter handshake file path: ")
        wordlist = self.get_input("Enter wordlist file path: ")
        PasswordCracker.crack_with_wordlist(handshake, wordlist)
    
    def crack_bruteforce(self) -> None:
        handshake = self.get_input("Enter handshake file path: ")
        essid = self.get_input("Enter ESSID: ")
        PasswordCracker.crack_without_wordlist(handshake, essid)
    
    def create_wordlist(self) -> None:
        try:
            min_len = int(self.get_input("Enter minimum password length: "))
            max_len = int(self.get_input("Enter maximum password length: "))
            chars = self.get_input("Enter character set: ")
            output = self.get_input("Enter output file path: ")
            PasswordCracker.create_wordlist(min_len, max_len, chars, output)
        except ValueError:
            print("❌ Lengths must be integers")
    
    def nmap_scan(self) -> None:
        target = self.get_input("Enter target IP/network: ")
        NetworkScanner.scan_with_nmap(target)
    
    def nikto_scan(self) -> None:
        url = self.get_input("Enter target URL: ")
        SecurityTools.scan_web_server(url)
    
    def gobuster_scan(self) -> None:
        url = self.get_input("Enter target URL: ")
        SecurityTools.directory_bruteforce(url)
    
    def hydra_attack(self) -> None:
        target = self.get_input("Enter target IP: ")
        username = self.get_input("Enter username: ")
        wordlist = self.get_input("Enter password file path: ")
        SecurityTools.brute_force_ssh(target, username, wordlist)
    
    def sqlmap_test(self) -> None:
        url = self.get_input("Enter target URL: ")
        SecurityTools.sql_injection(url)
    
    def netcat_listen(self) -> None:
        port = self.get_input("Enter port number: ", Validator.is_valid_port)
        SecurityTools.netcat_listen(port)
    
    def install_tools(self) -> None:
        SecurityTools.install_tools()
    
    def exit_program(self) -> None:
        print("\n👋 Exiting... Goodbye!")
        self.running = False
    
    def run(self) -> None:
        """Main application loop."""
        self.print_banner()
        self.print_warning()
        
        while self.running:
            self.print_menu()
            try:
                choice = input("Enter your choice: ").strip()
                print()  # Add spacing
                self.handle_choice(choice)
                print()  # Add spacing after operation
            except KeyboardInterrupt:
                print("\n\n⚠️  Interrupted by user. Returning to menu...")
                continue
            except Exception as e:
                logger.error(f"Unexpected error in main loop: {e}", exc_info=True)
                print(f"❌ Unexpected error: {e}")


def check_root() -> None:
    """Ensure script runs with root privileges."""
    if os.geteuid() != 0:
        logger.error("Script requires root privileges")
        print("❌ ERROR: This script must be run as root (sudo)")
        sys.exit(1)


def main() -> None:
    """Application entry point."""
    check_root()
    menu = MenuSystem()
    menu.run()


if __name__ == "__main__":
    main()