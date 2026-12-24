from enum import StrEnum


class Channel(StrEnum):
    WEB = "web"
    AIRBNB = "airbnb"
    BOOKING = "booking"
    WHATSAPP = "whatsapp"


class GuestStage(StrEnum):
    INQUIRY = "inquiry"
    PRE_ARRIVAL = "pre_arrival"
    IN_STAY = "in_stay"
    POST_STAY = "post_stay"
    CANCELLED = "cancelled"


class MessageStatus(StrEnum):
    DRAFT = "draft"
    PENDING_APPROVAL = "pending_approval"
    APPROVED = "approved"
    SENT = "sent"
    FAILED = "failed"
    REJECTED = "rejected"
