"""DCN Package — Decentralized Cognitive Network"""
from .core.node import DCNNode
from .network.router import QueryRouter
from .network.merger import ResponseMerger

__version__ = "0.1.0"
__author__ = "YOUR NAME"
__license__ = "CC BY 4.0"
__all__ = ["DCNNode", "QueryRouter", "ResponseMerger"]
