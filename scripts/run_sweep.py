"""Run the configured N/seed sweep with checkpointed recovery."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.experiment import main
if __name__ == '__main__':
    main('sweep')
