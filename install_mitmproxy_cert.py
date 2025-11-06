"""Install mitmproxy certificate to Windows certificate store."""

import subprocess
import sys
from pathlib import Path
import tempfile
import os

def install_mitmproxy_cert():
    """Install mitmproxy certificate to Windows certificate store."""
    
    print("Installing mitmproxy certificate...")
    
    # Get mitmproxy config directory
    config_dir = Path.home() / ".mitmproxy"
    cert_file = config_dir / "mitmproxy-ca-cert.pem"
    
    if not cert_file.exists():
        print("Certificate file not found. Starting mitmproxy to generate it...")
        # Start mitmproxy briefly to generate certificate
        try:
            proc = subprocess.Popen(["mitmdump", "--set", "confdir=" + str(config_dir)], 
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            # Wait a moment for cert generation
            import time
            time.sleep(3)
            proc.terminate()
            proc.wait()
        except Exception as e:
            print(f"Error generating certificate: {e}")
            return False
    
    if not cert_file.exists():
        print(f"Certificate still not found at: {cert_file}")
        return False
    
    print(f"Found certificate at: {cert_file}")
    
    # Convert PEM to CER format for Windows
    cer_file = config_dir / "mitmproxy-ca-cert.cer"
    
    try:
        # Copy PEM as CER (they're the same format)
        import shutil
        shutil.copy2(cert_file, cer_file)
        
        # Install certificate using certlm.msc (Certificate Manager)
        print(f"Installing certificate: {cer_file}")
        
        # Use PowerShell to install the certificate
        ps_command = f'''
        $cert = New-Object System.Security.Cryptography.X509Certificates.X509Certificate2("{cer_file}")
        $store = New-Object System.Security.Cryptography.X509Certificates.X509Store("Root", "LocalMachine")
        $store.Open("ReadWrite")
        $store.Add($cert)
        $store.Close()
        Write-Host "Certificate installed successfully"
        '''
        
        result = subprocess.run(
            ["powershell", "-Command", ps_command],
            capture_output=True,
            text=True,
            check=True
        )
        
        print("✓ Certificate installed successfully!")
        print("✓ mitmproxy should now be able to intercept HTTPS traffic")
        print("\nNote: You may need to restart WeChat for the changes to take effect.")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"✗ Failed to install certificate: {e}")
        print("You may need to run this script as Administrator")
        return False
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

if __name__ == "__main__":
    success = install_mitmproxy_cert()
    if not success:
        print("\nAlternative: You can manually install the certificate:")
        config_dir = Path.home() / ".mitmproxy"
        cert_file = config_dir / "mitmproxy-ca-cert.pem"
        print(f"1. Open {cert_file}")
        print("2. Right-click -> Install Certificate")
        print("3. Choose 'Local Machine' -> 'Trusted Root Certification Authorities'")
        sys.exit(1)