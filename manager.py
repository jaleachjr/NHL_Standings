"""
NHL Wildcard Standings Plugin for LEDMatrix
Displays current NHL wildcard standings with division leaders
"""

import logging
import requests
from datetime import datetime, timedelta
from typing import Dict, List, Optional

# Import from LEDMatrix base plugin system
try:
    from src.plugin_system.base_plugin import BasePlugin
except ImportError:
    # Fallback for development/testing
    class BasePlugin:
        def __init__(self, plugin_id, config, display_manager, cache_manager, plugin_manager):
            self.plugin_id = plugin_id
            self.config = config
            self.display_manager = display_manager
            self.cache_manager = cache_manager
            self.plugin_manager = plugin_manager
            self.logger = logging.getLogger(plugin_id)


class NHLWildcardStandingsPlugin(BasePlugin):
    """Plugin to display NHL wildcard standings on LED matrix"""
    
    # NHL API endpoints
    NHL_STANDINGS_API = "https://api-web.nhle.com/v1/standings/now"
    
    # Team abbreviation mappings
    TEAM_ABBREV = {
        "Anaheim Ducks": "ANA", "Boston Bruins": "BOS", "Buffalo Sabres": "BUF",
        "Calgary Flames": "CGY", "Carolina Hurricanes": "CAR", "Chicago Blackhawks": "CHI",
        "Colorado Avalanche": "COL", "Columbus Blue Jackets": "CBJ", "Dallas Stars": "DAL",
        "Detroit Red Wings": "DET", "Edmonton Oilers": "EDM", "Florida Panthers": "FLA",
        "Los Angeles Kings": "LAK", "Minnesota Wild": "MIN", "Montréal Canadiens": "MTL",
        "Montreal Canadiens": "MTL", "Nashville Predators": "NSH", "New Jersey Devils": "NJD",
        "New York Islanders": "NYI", "New York Rangers": "NYR", "Ottawa Senators": "OTT",
        "Philadelphia Flyers": "PHI", "Pittsburgh Penguins": "PIT", "San Jose Sharks": "SJS",
        "Seattle Kraken": "SEA", "St. Louis Blues": "STL", "Tampa Bay Lightning": "TBL",
        "Toronto Maple Leafs": "TOR", "Vancouver Canucks": "VAN", "Vegas Golden Knights": "VGK",
        "Washington Capitals": "WSH", "Winnipeg Jets": "WPG", "Arizona Coyotes": "ARI",
        "Utah Hockey Club": "UTA"
    }
    
    def __init__(self, plugin_id, config, display_manager, cache_manager, plugin_manager):
        """Initialize the NHL Wildcard Standings plugin"""
        super().__init__(plugin_id, config, display_manager, cache_manager, plugin_manager)
        
        self.logger.info("Initializing NHL Wildcard Standings plugin")
        
        # Cache key for standings data
        self.cache_key = f"{self.plugin_id}_standings"
        
        # Initialize standings data
        self.eastern_standings = []
        self.western_standings = []
        self.last_update = None
        
        # Load initial data
        self.update()
    
    def update(self) -> bool:
        """
        Fetch and update NHL standings data
        Returns True if successful, False otherwise
        """
        try:
            self.logger.info("Fetching NHL standings...")
            
            # Check cache first
            cached_data = self.cache_manager.get(self.cache_key)
            if cached_data and self._is_cache_valid(cached_data):
                self.logger.info("Using cached standings data")
                self._load_from_cache(cached_data)
                return True
            
            # Fetch fresh data from API
            response = requests.get(self.NHL_STANDINGS_API, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            # Process standings data
            self._process_standings(data)
            
            # Cache the data
            cache_data = {
                'eastern': self.eastern_standings,
                'western': self.western_standings,
                'timestamp': datetime.now().isoformat()
            }
            self.cache_manager.set(
                self.cache_key,
                cache_data,
                ttl=self.config.get('update_interval', 1800)
            )
            
            self.last_update = datetime.now()
            self.logger.info("Successfully updated NHL standings")
            return True
            
        except requests.RequestException as e:
            self.logger.error(f"Failed to fetch NHL standings: {e}")
            return False
        except Exception as e:
            self.logger.error(f"Error updating NHL standings: {e}", exc_info=True)
            return False
    
    def _is_cache_valid(self, cached_data: Dict) -> bool:
        """Check if cached data is still valid"""
        try:
            timestamp = datetime.fromisoformat(cached_data.get('timestamp', ''))
            age = (datetime.now() - timestamp).total_seconds()
            update_interval = self.config.get('update_interval', 1800)
            return age < update_interval
        except:
            return False
    
    def _load_from_cache(self, cached_data: Dict):
        """Load standings from cached data"""
        self.eastern_standings = cached_data.get('eastern', [])
        self.western_standings = cached_data.get('western', [])
        self.last_update = datetime.fromisoformat(cached_data.get('timestamp'))
    
    def _process_standings(self, data: Dict):
        """Process raw API standings data into organized format"""
        self.eastern_standings = []
        self.western_standings = []
        
        standings = data.get('standings', [])
        
        for team in standings:
            team_info = {
                'name': team.get('teamName', {}).get('default', ''),
                'abbrev': team.get('teamAbbrev', {}).get('default', ''),
                'conference': team.get('conferenceName', ''),
                'division': team.get('divisionName', ''),
                'wins': team.get('wins', 0),
                'losses': team.get('losses', 0),
                'otLosses': team.get('otLosses', 0),
                'points': team.get('points', 0),
                'gamesPlayed': team.get('gamesPlayed', 0),
                'divisionSequence': team.get('divisionSequence', 99),
                'conferenceSequence': team.get('conferenceSequence', 99),
                'leagueSequence': team.get('leagueSequence', 99),
                'wildcardSequence': team.get('wildcardSequence', 0),
                'goalsFor': team.get('goalFor', 0),
                'goalsAgainst': team.get('goalAgainst', 0),
                'streak': team.get('streakCount', 0)
            }
            
            # Get abbreviated name if not provided
            if not team_info['abbrev']:
                team_info['abbrev'] = self.TEAM_ABBREV.get(team_info['name'], team_info['name'][:3].upper())
            
            # Add to appropriate conference
            if 'Eastern' in team_info['conference']:
                self.eastern_standings.append(team_info)
            elif 'Western' in team_info['conference']:
                self.western_standings.append(team_info)
        
        # Sort by conference sequence (which represents the wildcard standings)
        self.eastern_standings.sort(key=lambda x: x['conferenceSequence'])
        self.western_standings.sort(key=lambda x: x['conferenceSequence'])
    
    def display(self, force_clear: bool = False) -> bool:
        """
        Render the wildcard standings on the LED matrix
        Returns True if successful
        """
        try:
            if force_clear:
                self.display_manager.clear()
                return True
            
            # Check if we have data
            if not self.eastern_standings and not self.western_standings:
                self.logger.warning("No standings data available to display")
                self.update()  # Try to fetch data
                if not self.eastern_standings and not self.western_standings:
                    return False
            
            # Get display configuration
            conference = self.config.get('conference', 'Both')
            teams_to_display = self.config.get('teams_to_display', 8)
            show_division_leaders = self.config.get('show_division_leaders', True)
            
            # Determine which conferences to display
            conferences_to_show = []
            if conference in ['Eastern', 'Both']:
                conferences_to_show.append(('Eastern', self.eastern_standings))
            if conference in ['Western', 'Both']:
                conferences_to_show.append(('Western', self.western_standings))
            
            # Clear the display
            self.display_manager.clear()
            
            # Render standings for each conference
            y_offset = 0
            for conf_name, standings in conferences_to_show:
                y_offset = self._render_conference_standings(
                    conf_name, 
                    standings[:teams_to_display],
                    y_offset
                )
            
            return True
            
        except Exception as e:
            self.logger.error(f"Error displaying standings: {e}", exc_info=True)
            return False
    
    def _render_conference_standings(self, conference: str, standings: List[Dict], y_offset: int) -> int:
        """
        Render standings for a conference
        Returns the new y_offset after rendering
        """
        # Get colors
        header_color = tuple(self.config.get('header_color', [0, 150, 255]))
        team_color = tuple(self.config.get('team_color', [255, 255, 255]))
        stats_color = tuple(self.config.get('stats_color', [200, 200, 200]))
        wildcard_color = tuple(self.config.get('wildcard_color', [255, 165, 0]))
        
        # Render conference header
        header_text = f"{conference} Conference"
        self.display_manager.draw_text(
            header_text,
            x=2,
            y=y_offset + 10,
            color=header_color,
            font_path="assets/fonts/6x10.bdf"
        )
        y_offset += 14
        
        # Render column headers
        self.display_manager.draw_text(
            "Rank Team      W  L  OT Pts",
            x=2,
            y=y_offset + 8,
            color=stats_color,
            font_path="assets/fonts/4x6.bdf"
        )
        y_offset += 12
        
        # Render each team
        for i, team in enumerate(standings, 1):
            # Determine if this is a wildcard team (typically positions 4-5 in conference)
            is_wildcard = team.get('wildcardSequence', 0) > 0
            color = wildcard_color if is_wildcard else team_color
            
            # Format team line
            team_line = f"{i:2d}. {team['abbrev']:3s} {team['wins']:3d} {team['losses']:2d} {team['otLosses']:2d} {team['points']:3d}"
            
            self.display_manager.draw_text(
                team_line,
                x=2,
                y=y_offset + 8,
                color=color,
                font_path="assets/fonts/4x6.bdf"
            )
            y_offset += 10
        
        return y_offset + 5  # Add spacing before next conference
    
    def get_status(self) -> Dict:
        """Get current plugin status"""
        return {
            'last_update': self.last_update.isoformat() if self.last_update else None,
            'eastern_teams': len(self.eastern_standings),
            'western_teams': len(self.western_standings),
            'update_interval': self.config.get('update_interval', 1800)
        }


# Plugin entry point
def create_plugin(plugin_id, config, display_manager, cache_manager, plugin_manager):
    """Factory function to create plugin instance"""
    return NHLWildcardStandingsPlugin(
        plugin_id,
        config,
        display_manager,
        cache_manager,
        plugin_manager
    )
