"""
Module voor het laden en valideren van configuratiebestanden.
"""

import json
import yaml
from pathlib import Path
from typing import Dict, List, Any


class ConfigLoader:
    """Laadt en valideert YAML/JSON configuratiebestanden."""
    
    @staticmethod
    def load_config(file_path: str) -> Dict[str, List[Dict[str, str]]]:
        """
        Laadt een YAML of JSON configuratiebestand.
        
        Args:
            file_path: Pad naar het configuratiebestand
            
        Returns:
            Dictionary met applicatie configuratie
            
        Raises:
            FileNotFoundError: Als het bestand niet bestaat
            ValueError: Als het bestand een ongeldig formaat heeft
        """
        path = Path(file_path)
        
        if not path.exists():
            raise FileNotFoundError(f"Configuratiebestand niet gevonden: {file_path}")
        
        with open(path, 'r', encoding='utf-8') as f:
            if path.suffix.lower() in ['.yaml', '.yml']:
                config = yaml.safe_load(f)
            elif path.suffix.lower() == '.json':
                config = json.load(f)
            else:
                raise ValueError(f"Onondersteund bestandsformaat: {path.suffix}. Gebruik .yaml, .yml of .json")
        
        ConfigLoader._validate_config(config)
        return config
    
    @staticmethod
    def _validate_config(config: Dict[str, Any]) -> None:
        """
        Valideert de structuur van de configuratie.
        
        Args:
            config: De te valideren configuratie
            
        Raises:
            ValueError: Als de configuratie ongeldig is
        """
        if not isinstance(config, dict):
            raise ValueError("Configuratie moet een dictionary zijn")
        
        if 'applications' not in config:
            raise ValueError("Configuratie moet een 'applications' sleutel bevatten")
        
        if not isinstance(config['applications'], list):
            raise ValueError("'applications' moet een list zijn")
        
        required_fields = ['naam', 'huidige_versie', 'download_url', 'helm_repo_url', 'helm_chart_naam']
        
        for idx, app in enumerate(config['applications']):
            if not isinstance(app, dict):
                raise ValueError(f"Applicatie {idx} moet een dictionary zijn")
            
            for field in required_fields:
                if field not in app:
                    raise ValueError(f"Applicatie {idx} mist verplicht veld: '{field}'")
                
                if not isinstance(app[field], str):
                    raise ValueError(f"Veld '{field}' in applicatie {idx} moet een string zijn")
    
    @staticmethod
    def save_config(config: Dict[str, List[Dict[str, str]]], file_path: str, format: str = 'yaml') -> None:
        """
        Slaat configuratie op als YAML of JSON bestand.
        
        Args:
            config: De te bewaren configuratie
            file_path: Pad waar het bestand moet worden opgeslagen
            format: 'yaml' of 'json'
        """
        path = Path(file_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(path, 'w', encoding='utf-8') as f:
            if format.lower() == 'yaml':
                yaml.dump(config, f, default_flow_style=False, allow_unicode=True, sort_keys=False)
            elif format.lower() == 'json':
                json.dump(config, f, indent=2, ensure_ascii=False)
            else:
                raise ValueError(f"Onondersteund formaat: {format}. Gebruik 'yaml' of 'json'")
