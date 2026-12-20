import yaml
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CONFIG_FILE = PROJECT_ROOT / "config" / "settings.example.yaml"


def load_config():
    with open(CONFIG_FILE, "r", encoding="utf-8") as file:
        return yaml.safe_load(file)


if __name__ == "__main__":
    settings = load_config()
    print("Project:", settings["project"]["name"])
    print("Database:", settings["database"]["database"])
    print("Reporting month:", settings["reporting"]["report_month"])