from statemachine import StateMachine, State


class OrderEscrowFSM(StateMachine):
    """
    Manages transaction states and category testing timers.
    """
    # States
    requested = State('REQUESTED', initial=True)
    bidding_open = State('BIDDING_OPEN')
    bid_accepted = State('BID_ACCEPTED')
    pending_payment = State('PENDING_PAYMENT')
    paid_escrow = State('PAID_ESCROW')
    in_transit = State('IN_TRANSIT')
    delivered_testing = State('DELIVERED_TESTING')  # Testing Timer Active
    completed = State('COMPLETED')  # Vendor Paid
    disputed = State('DISPUTED')  # Funds Frozen
    refunded = State('REFUNDED')

    # Transitions
    open_bids = requested.to(bidding_open)
    accept_bid = bidding_open.to(bid_accepted)
    initiate_payment = bid_accepted.to(pending_payment)
    payment_confirmed = pending_payment.to(paid_escrow)
    dispatch = paid_escrow.to(in_transit)
    mark_delivered = in_transit.to(delivered_testing)

    # Finalizations
    buyer_approved = delivered_testing.to(completed)
    timer_expired = delivered_testing.to(completed)
    raise_dispute = delivered_testing.to(disputed)
    resolve_refund = disputed.to(refunded)

    def __init__(self, order_id: str, testing_hours: int = 24):
        self.order_id = order_id
        self.testing_hours = testing_hours
        super().__init__()

    def on_enter_paid_escrow(self):
        """Action performed when payment enters escrow"""
        print(f"Order {self.order_id}: Funds locked in escrow account. Triggering Dispatch & GIT Micro-Insurance.")

    def on_enter_completed(self):
        """Action performed when testing timer expires or buyer approves"""
        print(f"Order {self.order_id}: Escrow released. Triggering Safaricom B2C payout to Vendor.")