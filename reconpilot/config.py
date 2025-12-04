import yaml
from pathlib import Path
from typing import List, Optional, Dict, Any
from dataclasses import dataclass, field

@dataclass
class ScopeConfig:
    target: str
    in_scope: List[str] = field(default_factory=list)
    out_of_scope: List[str] = field(default_factory=list)
    credentials: Optional[Dict[str, Any]] = None
    api_keys: Dict[str, str] = field(default_factory=dict)
    options: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def load(cls, path: Path) -> "ScopeConfig":
        if not path.exists():
            raise FileNotFoundError(f"Config file not found: {path}")
        
        with open(path, "r") as f:
            data = yaml.safe_load(f)
        
        return cls(
            target=data.get("target", ""),
            in_scope=data.get("in_scope", []),
            out_of_scope=data.get("out_of_scope", []),
            credentials=data.get("credentials"),
            api_keys=data.get("api_keys", {}),
            options=data.get("options", {})
        )
