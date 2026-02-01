# NHL Wildcard Standings Plugin - Quick Start Guide

## Installation Steps

### Option 1: Via GitHub (Recommended)

1. **Upload to GitHub**:
   - Create a new repository named `ledmatrix-nhl-wildcard-standings`
   - Upload all files from the `nhl-wildcard-standings` folder

2. **Install via Plugin Manager**:
   - Open LEDMatrix web interface: `http://your-pi-ip:5000`
   - Go to **Plugin Manager** tab
   - Under "Install from GitHub" section:
     * Enter: `https://github.com/YOUR_USERNAME/ledmatrix-nhl-wildcard-standings`
     * Click **Install**
   - Toggle plugin to **Enabled**

3. **Configure**:
   - Go to **Plugin Settings** tab
   - Adjust settings as desired
   - Click **Save**

### Option 2: Manual Installation

1. **Copy to Raspberry Pi**:
   ```bash
   # On your Raspberry Pi
   cd /path/to/LEDMatrix/plugins/
   
   # Upload the nhl-wildcard-standings folder here
   # You can use scp, SFTP, or USB drive
   ```

2. **Install Dependencies**:
   ```bash
   cd nhl-wildcard-standings
   pip install -r requirements.txt --break-system-packages
   ```

3. **Add Configuration**:
   Edit `/path/to/LEDMatrix/config/config.json` and add:
   ```json
   {
     "nhl-wildcard-standings": {
       "enabled": true,
       "update_interval": 1800,
       "display_duration": 20,
       "conference": "Both"
     }
   }
   ```

4. **Restart LEDMatrix**:
   ```bash
   sudo systemctl restart ledmatrix
   ```

## Verification

Check that the plugin is working:

```bash
# View logs
journalctl -u ledmatrix -f

# Look for messages like:
# "Initializing NHL Wildcard Standings plugin"
# "Fetching NHL standings..."
# "Successfully updated NHL standings"
```

## Configuration Tips

### Display Only Your Conference

Eastern Conference only:
```json
{
  "conference": "Eastern",
  "teams_to_display": 8
}
```

Western Conference only:
```json
{
  "conference": "Western",
  "teams_to_display": 8
}
```

### Customize Colors for Your Team

Example for Toronto Maple Leafs fans (blue and white):
```json
{
  "header_color": [0, 47, 135],
  "team_color": [255, 255, 255],
  "wildcard_color": [0, 47, 135]
}
```

### Reduce Update Frequency (Save Bandwidth)

```json
{
  "update_interval": 3600
}
```

### Show More Teams

```json
{
  "teams_to_display": 10
}
```

## Troubleshooting

### Plugin Not Showing Up

1. Check plugin is in correct directory:
   ```bash
   ls /path/to/LEDMatrix/plugins/nhl-wildcard-standings/
   ```

2. Verify manifest.json is valid:
   ```bash
   cat /path/to/LEDMatrix/plugins/nhl-wildcard-standings/manifest.json
   ```

3. Check LEDMatrix logs for errors

### No Data Displaying

1. Test NHL API manually:
   ```bash
   curl https://api-web.nhle.com/v1/standings/now
   ```

2. Verify internet connection

3. Check update_interval isn't too long

### Display Formatting Issues

1. Ensure your LED matrix is large enough (64x32 minimum recommended)
2. Adjust `teams_to_display` to fit your screen
3. Check font paths exist in LEDMatrix assets folder

## Next Steps

1. Customize colors to match your favorite team
2. Adjust update interval based on your needs
3. Configure which conference(s) to display
4. Monitor throughout the season to track playoff races!

## Support

- GitHub Issues: Report bugs or request features
- LEDMatrix Discord: https://discord.com/invite/uW36dVAtcT
- NHL API Docs: https://github.com/Zmalski/NHL-API-Reference

Enjoy tracking the NHL wildcard race! 🏒
