#!/bin/bash
# Fix for running GUI applications in WSL

# Get the IP address of the Windows host
WINDOWS_IP=$(grep -m 1 nameserver /etc/resolv.conf | awk '{print $2}')

# Apply changes to current session
export DISPLAY=$WINDOWS_IP:0.0
export LIBGL_ALWAYS_INDIRECT=1

# Check if already in .bashrc
if ! grep -q "export DISPLAY=.*:0" ~/.bashrc; then
  echo "" >> ~/.bashrc
  echo "# X11 display configuration for WSL" >> ~/.bashrc
  echo "export DISPLAY=$WINDOWS_IP:0.0" >> ~/.bashrc
  echo "export LIBGL_ALWAYS_INDIRECT=1" >> ~/.bashrc
  echo "Added X11 display configuration to ~/.bashrc"
fi

echo "Environment variables set:"
echo "DISPLAY=$DISPLAY"
echo "LIBGL_ALWAYS_INDIRECT=$LIBGL_ALWAYS_INDIRECT"
echo ""
echo "==== WSL GUI Setup Instructions ===="
echo "1. Install VcXsrv on Windows from: https://sourceforge.net/projects/vcxsrv/"
echo "2. Launch XLaunch from the Start menu"
echo "3. Select 'Multiple Windows' in the first screen"
echo "4. Select 'Start no client' in the second screen"
echo "5. In the Extra settings screen:"
echo "   - Check 'Disable access control'"
echo "   - Make sure 'Native opengl' is NOT checked"
echo "6. Click 'Next' and then 'Finish'"
echo "7. If Windows Firewall prompts, allow VcXsrv on both private and public networks"
echo "8. Run your GUI app with './run_clide.sh'"
echo ""
echo "NOTE: You need to run VcXsrv every time before using GUI apps in WSL" 