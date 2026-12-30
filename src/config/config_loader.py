"""
Centralized Configuration Loader.

This module provides a single function to load secrets into the environment.
It prioritizes the Streamlit `secrets.toml` file, making it the single
source of truth for secrets.
"""

import os
import re
import sys
from pathlib import Path


def load_secrets_into_environment():
    """
    Loads secrets from .streamlit/secrets.toml and sets them as environment variables.
    This allows non-Streamlit scripts to access the same secrets as the Streamlit app.
    """
    try:
        project_root = Path(__file__).parent.parent.parent.resolve()
        secrets_file = project_root / ".streamlit" / "secrets.toml"
        if not secrets_file.exists():
            return
        import toml

        secrets = toml.load(secrets_file)
        all_secrets = {}
        for section, values in secrets.items():
            for key, value in values.items():
                env_var_name = f"{section.upper()}_{key.upper()}"
                all_secrets[env_var_name] = str(value)
        for env_var_name, value in all_secrets.items():

            def replacer(match):
                placeholder_name = match.group(1)
                if placeholder_name in all_secrets:
                    return all_secrets[placeholder_name]
                elif placeholder_name in os.environ:
                    return os.environ[placeholder_name]
                return match.group(0)

            resolved_value = re.sub("\\$\\{(\\w+)\\}", replacer, str(value))
            os.environ[env_var_name] = resolved_value
            if env_var_name == "AUTOGEN_OAI_CONFIG_LIST":
                os.environ["OAI_CONFIG_LIST"] = resolved_value
    except (ImportError, FileNotFoundError):
        pass
    except Exception as e:
        print(
            f"Warning: Could not load secrets from .streamlit/secrets.toml. Error: {e}",
            file=sys.stderr,
        )
