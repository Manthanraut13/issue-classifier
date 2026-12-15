"""
Label Mapping

Maps raw GitHub labels to project-specific categories:
- Category: Bug, Enhancement, Feature-request
- Priority: P-high, P-medium, P-low (or critical-urgent, important-soon, etc.)
- Component: Authentication, Crash, UI, etc.
- Team: T-compiler, sig/*, area/*

Label mapping YAMLs should be placed in configs/label_mapping/ directory.
"""

import yaml
from pathlib import Path
from typing import Dict, Optional, Any

# Paths to mapping configuration files
CONFIGS_DIR = Path("configs")
LABEL_MAPPING_DIR = CONFIGS_DIR / "label_mapping"

# Default mapping files (created during Phase 2)
CATEGORY_MAPPING_FILE = LABEL_MAPPING_DIR / "category_mapping.yaml"
PRIORITY_MAPPING_FILE = LABEL_MAPPING_DIR / "priority_mapping.yaml"
COMPONENT_MAPPING_FILE = LABEL_MAPPING_DIR / "component_mapping.yaml"
TEAM_MAPPING_FILE = LABEL_MAPPING_DIR / "team_mapping.yaml"


def load_mapping(file_path: Path) -> Dict[str, str]:
    """Load a YAML mapping file.
    
    YAML format should be:
    github_label: project_label
    """
    if not file_path.exists():
        return {}
    
    with open(file_path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    
    if isinstance(data, dict):
        return {str(k).strip(): str(v).strip() for k, v in data.items()}
    return {}


def ensure_mappings_exist():
    """Ensure mapping YAML files exist, create defaults if not."""
    LABEL_MAPPING_DIR.mkdir(parents=True, exist_ok=True)
    
    # Create default mappings if they don't exist
    defaults = {
        CATEGORY_MAPPING_FILE: {
            "bug": "Bug",
            "enhancement": "Enhancement",
            "feature-request": "Feature-request",
        },
        PRIORITY_MAPPING_FILE: {
            "P-high": "High",
            "P-medium": "Medium",
            "P-low": "Low",
            "critical-urgent": "High",
            "important-soon": "Medium",
            "important-longterm": "Low",
            "backlog": "Low",
        },
        COMPONENT_MAPPING_FILE: {
            "Authentication": "Authentication",
            "Crash": "Crash",
            "UI": "UI",
            "API": "API",
            "Performance": "Performance",
        },
        TEAM_MAPPING_FILE: {
            "T-compiler": "T-compiler",
            "T-doc": "T-docs",
            "T-design": "T-design",
        },
    }
    
    for filepath, mapping in defaults.items():
        if not filepath.exists():
            filepath.write_text(
                yaml.dump(mapping, default_flow_style=False, allow_unicode=True),
                encoding="utf-8",
            )
            print(f"Created default mapping: {filepath}")


def map_category(github_label: str, category_mapping: Dict[str, str]) -> str:
    """Map a GitHub label to a Category.
    
    Returns the mapped category or 'Unknown' if no mapping found.
    """
    mapped = category_mapping.get(github_label.lower())
    return mapped if mapped else "Unknown"


def map_priority(github_label: str, priority_mapping: Dict[str, str]) -> str:
    """Map a GitHub label to a Priority.
    
    Returns the mapped priority or 'Medium' as default.
    """
    mapped = priority_mapping.get(github_label.lower())
    return mapped if mapped else "Medium"


def map_component(github_label: str, component_mapping: Dict[str, str]) -> str:
    """Map a GitHub label to a Component.
    
    Returns the mapped component or 'Other' as default.
    """
    mapped = component_mapping.get(github_label.lower())
    return mapped if mapped else "Other"


def map_team(github_label: str, team_mapping: Dict[str, str]) -> str:
    """Map a GitHub label to a Team.
    
    Returns the mapped team or 'Unknown' as default.
    """
    mapped = team_mapping.get(github_label.lower())
    return mapped if mapped else "Unknown"


def extract_labels_from_issue(issue: Dict) -> Dict[str, str]:
    """Extract and map all label types from a GitHub issue.
    
    Returns dict with category, priority, component, team.
    """
    # Load mappings
    category_mapping = load_mapping(CATEGORY_MAPPING_FILE)
    priority_mapping = load_mapping(PRIORITY_MAPPING_FILE)
    component_mapping = load_mapping(COMPONENT_MAPPING_FILE)
    team_mapping = load_mapping(TEAM_MAPPING_FILE)
    
    # Get raw labels from issue
    raw_labels = issue.get("labels", [])
    if isinstance(raw_labels, list):
        label_names = [lbl.get("name", "").lower() for lbl in raw_labels]
    else:
        label_names = []
    
    # Determine primary labels (take the first matching label per category)
    # For categories, use the GitHub labels directly
    category = map_category(raw_labels[0] if raw_labels else "", category_mapping) if raw_labels else "Unknown"
    priority = map_priority(raw_labels[0] if raw_labels else "", priority_mapping) if raw_labels else "Medium"
    component = map_component(raw_labels[0] if raw_labels else "", component_mapping) if raw_labels else "Other"
    team = map_team(raw_labels[0] if raw_labels else "", team_mapping) if raw_labels else "Unknown"
    
    return {
        "category": category,
        "priority": priority,
        "component": component,
        "team": team,
    }