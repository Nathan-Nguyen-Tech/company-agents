"""
BackOffice Kho Agent

Automated purchasing assistant for medical laboratory that calculates supply
and chemical requirements based on customer volume and service packages,
compares with current inventory, and generates purchase orders.

Version: 1.0.0
Author: Company Agents System
"""

from .agent import BackOfficeKhoAgent

__version__ = "1.0.0"
__all__ = ["BackOfficeKhoAgent"]
