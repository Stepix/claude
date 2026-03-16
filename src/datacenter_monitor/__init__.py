"""
Datacenter Monitor - Agent per il monitoraggio del mercato datacenter in Italia.

Utilizza Claude API con web search per identificare aziende,
monitorare attività e generare report di mercato.
"""

from .agent import DatacenterMonitorAgent
from .models import Company, CompanyActivity, MarketReport

__all__ = ["DatacenterMonitorAgent", "Company", "CompanyActivity", "MarketReport"]
__version__ = "1.0.0"
