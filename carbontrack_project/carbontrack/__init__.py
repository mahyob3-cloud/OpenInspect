"""CarbonTrack: transparent greenhouse-gas calculations."""

from carbontrack.calculator import calculate
from carbontrack.models import Activity, EmissionFactor, EmissionResult

__all__ = ["Activity", "EmissionFactor", "EmissionResult", "calculate"]
__version__ = "0.1.0"
