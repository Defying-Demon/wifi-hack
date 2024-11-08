# Network Security Testing Framework

A comprehensive educational tool for authorized network security testing and ethical hacking practice.

## ⚠️ Legal Disclaimer

**READ THIS CAREFULLY BEFORE USING THIS TOOL**

This tool is designed **ONLY** for:
- Educational purposes
- Authorized security testing
- Penetration testing with explicit written permission
- Research in controlled environments

**Unauthorized access to computer networks is ILLEGAL** and may result in criminal prosecution under laws including:
- Computer Fraud and Abuse Act (CFAA)
- Electronic Communications Privacy Act (ECPA)
- Local cybercrime legislation

**YOU MUST HAVE EXPLICIT WRITTEN PERMISSION** from the network owner before conducting any security tests.

**The author assumes NO LIABILITY for misuse of this tool.**

---

## 🚀 Features

### Wireless Security Testing
- Monitor mode management
- Wireless network scanning
- WPA/WPA2 handshake capture
- WPS attack capabilities
- Deauthentication attacks

### Password Cracking
- Dictionary-based attacks
- Brute-force capabilities
- Custom wordlist generation
- Support for rockyou.txt wordlist

### Network Reconnaissance
- Nmap network scanning
- Web server vulnerability scanning (Nikto)
- Directory enumeration (Gobuster)
- Port scanning

### Exploitation Tools
- SSH brute-force attacks (Hydra)
- SQL injection testing (SQLMap)
- Network listening (Netcat)
- Automated tool installation

---

## 📋 Requirements

### System Requirements
- **Operating System**: Linux (Kali Linux, Ubuntu, Debian-based)
- **Privileges**: Root/sudo access required
- **Python**: Python 3.7 or higher
- **Wireless Adapter**: Monitor mode capable (for wireless testing)

### Dependencies

The tool will automatically install these packages if missing:

#### Core Wireless Tools
- `aircrack-ng` - Wireless security testing suite
- `airodump-ng` - Wireless packet capture
- `aireplay-ng` - Packet injection
- `reaver` - WPS attack tool
- `pixiewps` - WPS PIN recovery
- `bully` - WPS brute-force
- `wifite` - Automated wireless auditing

#### Network & Web Tools
- `nmap` - Network scanner
- `nikto` - Web server scanner
- `gobuster` - Directory/file brute-forcer
- `hydra` - Network login cracker
- `sqlmap` - SQL injection tool

#### Utilities
- `crunch` - Wordlist generator
- `netcat-traditional` - Network utility
- `xterm` - Terminal emulator
- `wordlists` - Common wordlists

---

## 🔧 Installation

### 1. Clone the Repository

```bash
git clone https://github.com/Defying-Demon/wifi-hack.git
cd wifi-hack
```

### 2. Make the Script Executable

```bash
chmod +x wifi_hacking.py
```

### 3. Install Dependencies (Optional)

Use option 16 in the menu, or manually:

```bash
sudo apt update
sudo apt install -y aircrack-ng crunch xterm wordlists reaver \
                    pixiewps bully wifite nmap hydra nikto \
                    netcat-traditional gobuster sqlmap
```

---

## 💻 Usage

### Basic Usage

```bash
sudo ./wifi_hacking.py
```

**Note**: Root privileges are required for most operations.

### Main Menu Options

```
WIRELESS OPERATIONS:
  1) Start monitor mode
  2) Stop monitor mode
  3) Scan wireless networks
  4) Capture WPA handshake
  5) Perform WPS attack

PASSWORD CRACKING:
  6) Crack handshake (rockyou.txt)
  7) Crack handshake (custom wordlist)
  8) Crack handshake (brute force)
  9) Create custom wordlist

NETWORK SCANNING:
 10) Scan network with Nmap
 11) Scan web server with Nikto
 12) Brute-force directories (Gobuster)

EXPLOITATION:
 13) Brute-force SSH login (Hydra)
 14) Test SQL injection (SQLMap)
 15) Listen with Netcat

UTILITIES:
 16) Install required tools
  0) Exit
```

---

## 📖 Usage Examples

### Example 1: Wireless Network Testing

```bash
# 1. Start the tool
sudo python3 wifi_hacking.py

# 2. Start monitor mode (Option 1)
Enter interface name: wlan0

# 3. Scan for networks (Option 3)
Enter interface name: wlan0mon

# 4. Capture handshake (Option 4)
Enter interface name: wlan0mon
Enter target BSSID: AA:BB:CC:DD:EE:FF
Enter channel: 6
Enter output file path: /tmp/handshake
Enter deauth packet count: 10

# 5. Crack handshake (Option 6)
Enter handshake file path: /tmp/handshake-01.cap
```

### Example 2: Network Scanning

```bash
# Scan network with Nmap (Option 10)
Enter target IP/network: 192.168.1.0/24

# Scan web server (Option 11)
Enter target URL: http://192.168.1.100
```

### Example 3: Create Custom Wordlist

```bash
# Create wordlist (Option 9)
Enter minimum password length: 8
Enter maximum password length: 10
Enter character set: abcdefghijklmnopqrstuvwxyz0123456789
Enter output file path: /tmp/custom_wordlist.txt
```

---

## 📁 File Structure

```
wifi-hack/
├── wifi_hacking.py          # Main application
├── security_test.log          # Log file (auto-generated)
├── README.md                  # This file
└── LICENSE                    # License information
```

---

## 🛠️ Configuration

### Logging

Logs are automatically saved to `security_test.log` in the current directory.

Log format:
```
2025-10-03 10:30:15 - INFO - Starting monitor mode on wlan0
2025-10-03 10:30:20 - INFO - Monitor mode started successfully
```

### Default Wordlist Locations

- RockYou: `/usr/share/wordlists/rockyou.txt`
- DirBuster: `/usr/share/wordlists/dirbuster/directory-list-2.3-medium.txt`

---

## 🔍 Troubleshooting

### Common Issues

#### "Invalid interface" Error
**Solution**: Check available interfaces:
```bash
iwconfig
```

#### "File not found: rockyou.txt"
**Solution**: Extract the wordlist:
```bash
sudo gunzip /usr/share/wordlists/rockyou.txt.gz
```

#### Monitor Mode Not Starting
**Solution**: Kill interfering processes:
```bash
sudo airmon-ng check kill
sudo systemctl restart NetworkManager
```

#### Permission Denied
**Solution**: Run with sudo:
```bash
sudo python3 wifi_hacking.py
```

#### Tool Not Installed
**Solution**: Use option 16 to install all required tools, or install manually:
```bash
sudo apt install <tool-name>
```

---

## 🤝 Contributing

Contributions are welcome! Please follow these guidelines:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/improvement`)
3. Commit your changes (`git commit -am 'Add new feature'`)
4. Push to the branch (`git push origin feature/improvement`)
5. Create a Pull Request

### Code Style
- Follow PEP 8 guidelines
- Add type hints
- Include docstrings
- Write meaningful commit messages

---

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

---

## 👨‍💻 Author

**Defying Demon** ([@defyingdemonprogram](https://github.com/defyingdemonprogram))

---

## 🙏 Acknowledgments

- Aircrack-ng team for wireless security tools
- Offensive Security for Kali Linux
- All open-source security tool developers
- The ethical hacking community

---

## 📚 Educational Resources

### Recommended Learning Materials
- [Aircrack-ng Documentation](https://www.aircrack-ng.org/documentation.html)
- [OWASP Testing Guide](https://owasp.org/www-project-web-security-testing-guide/)
- [Kali Linux Tools](https://www.kali.org/tools/)
- [Penetration Testing Execution Standard](http://www.pentest-standard.org/)

### Online Courses
- Offensive Security Certified Professional (OSCP)
- Certified Ethical Hacker (CEH)
- eLearnSecurity certifications

---

## ⚖️ Responsible Disclosure

If you discover vulnerabilities:

1. **DO NOT** exploit them on production systems
2. Report to the system owner immediately
3. Follow responsible disclosure practices
4. Allow reasonable time for fixes before public disclosure

---

## 📞 Support

For issues, questions, or suggestions:

- **GitHub Issues**: [Create an issue](https://github.com/Defying-Demon-Demon/wifi-hack/issues)

---

## 🔐 Security Notice

This tool should only be used in:
- Isolated lab environments
- Virtual machines
- Networks you own
- Authorized penetration testing engagements with signed contracts

**NEVER USE ON UNAUTHORIZED NETWORKS**

---

**Remember: With great power comes great responsibility. Use this tool ethically and legally.**