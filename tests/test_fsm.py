import pytest
from app.services.escrow_fsm import OrderEscrowFSM


def test_fsm_initial_state():
    """Verify state machine initializes in REQUESTED state."""
    fsm = OrderEscrowFSM(order_id="ORD-1001")
    assert fsm.current_state.name == "REQUESTED"


def test_fsm_happy_path_transitions():
    """Verify full order lifecycle from requested to completed."""
    fsm = OrderEscrowFSM(order_id="ORD-1002")

    # Transitions
    fsm.open_bids()
    assert fsm.current_state.name == "BIDDING_OPEN"

    fsm.accept_bid()
    assert fsm.current_state.name == "BID_ACCEPTED"

    fsm.initiate_payment()
    assert fsm.current_state.name == "PENDING_PAYMENT"

    fsm.payment_confirmed()
    assert fsm.current_state.name == "PAID_ESCROW"

    fsm.dispatch()
    assert fsm.current_state.name == "IN_TRANSIT"

    fsm.mark_delivered()
    assert fsm.current_state.name == "DELIVERED_TESTING"

    # Testing window closes, funds released to vendor
    fsm.timer_expired()
    assert fsm.current_state.name == "COMPLETED"


def test_fsm_dispute_flow():
    """Verify dispute transition from delivered testing state."""
    fsm = OrderEscrowFSM(order_id="ORD-1003")

    # Fast forward to testing phase
    fsm.open_bids()
    fsm.accept_bid()
    fsm.initiate_payment()
    fsm.payment_confirmed()
    fsm.dispatch()
    fsm.mark_delivered()

    # Buyer identifies defect
    fsm.raise_dispute()
    assert fsm.current_state.name == "DISPUTED"

    # Escrow resolves refund
    fsm.resolve_refund()
    assert fsm.current_state.name == "REFUNDED"