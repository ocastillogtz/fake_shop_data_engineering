from dataclasses import dataclass
from datetime import datetime
from typing import Optional, List
from uuid import UUID


@dataclass
class ClientIdentifiedEvent:
    event_type: str
    order_id: UUID
    client_id: UUID
    is_new_client: bool
    email: Optional[str]
    occurred_at: datetime

@dataclass
class CartItem:
    item_id: int
    quantity: int
    unit_price: float

@dataclass
class CartCheckedOutEvent:
    event_type: str
    order_id: UUID
    client_email: Optional[str]
    items: List[CartItem]
    occurred_at: datetime


@dataclass
class InventoryItem:
    item_id: int
    quantity: int


@dataclass
class InventoryReserveRequestedEvent:
    event_type: str
    order_id: UUID
    items: List[InventoryItem]
    occurred_at: datetime


@dataclass
class InventoryReservedEvent:
    event_type: str
    order_id: UUID
    occurred_at: datetime


@dataclass
class InventoryRejectedEvent:
    event_type: str
    order_id: UUID
    reason: str
    occurred_at: datetime