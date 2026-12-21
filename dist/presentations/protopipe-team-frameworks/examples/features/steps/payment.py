from behave import given, then, when


class Provider:
    """Test double. The provider deduplicates capture requests by key."""

    def __init__(self):
        self.captures = {}

    def capture(self, order, key):
        return self.captures.setdefault(key, order)

    def charges(self, order):
        return list(self.captures.values()).count(order)


def pay(context, order, device):
    scope = context.config.userdata.get("key_scope", "order")
    key = {"device": (order, device), "order": order}[scope]
    return context.provider.capture(order, key)


@given("the provider captured order {order} but the {device} lost the reply")
def lost_reply(context, order, device):
    context.provider = Provider()
    pay(context, order, device)  # Ignore the acknowledgement after capture.


@when("the customer retries order {order} on a {device}")
def retry(context, order, device):
    pay(context, order, device)


@then("order {order} has {count:d} charge")
def check(context, order, count):
    actual = context.provider.charges(order)
    assert actual == count, f"expected {count}, observed {actual}"
