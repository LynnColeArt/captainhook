import pytest

from captainhook import Filters, Hooks


@pytest.fixture(params=["action", "filter"])
def callbacks(request):
    if request.param == "action":
        hooks = Hooks()
        return hooks.add_action, hooks.remove_action, hooks.do_action
    filters = Filters()
    return filters.add_filter, filters.remove_filter, filters.apply_filters


class Listener:
    def __init__(self):
        self.received = []

    def receive(self, value):
        self.received.append(value)
        return value

    def receive_other(self, value):
        self.received.append(("other", value))
        return value


def test_remove_fresh_bound_method_lookup(callbacks):
    add, remove, run = callbacks
    first, second = Listener(), Listener()
    add("title", first.receive)
    add("title", second.receive)
    add("title", first.receive_other)
    add("title", first.receive)

    remove("title", first.receive)
    run("title", "chapter")

    assert first.received == [("other", "chapter")]
    assert second.received == ["chapter"]


def test_remove_fresh_builtin_method_lookup(callbacks):
    add, remove, run = callbacks
    first, second = [], []
    add("title", first.append)
    add("title", second.append)

    remove("title", first.append)
    run("title", "chapter")

    assert first == []
    assert second == ["chapter"]


def test_callable_objects_still_match_by_identity(callbacks):
    class EqualListener(Listener):
        __call__ = Listener.receive

        def __eq__(self, other):
            return isinstance(other, EqualListener)

    add, remove, run = callbacks
    first, second = EqualListener(), EqualListener()
    add("title", first)
    add("title", second)

    remove("title", first)
    run("title", "still here")

    assert not first.received
    assert second.received == ["still here"]


def test_callable_proxy_removal_does_not_inspect_class(callbacks):
    class CallableProxy(Listener):
        __call__ = Listener.receive

        @property
        def __class__(self):
            raise AssertionError("remove inspected an arbitrary callable")

        def __eq__(self, other):
            raise AssertionError("remove compared arbitrary callable objects")

    add, remove, run = callbacks
    first, second = CallableProxy(), CallableProxy()
    listener = Listener()
    bound = listener.receive
    add("title", bound)
    add("title", first)
    add("title", second)

    remove("title", first)
    remove("title", bound)
    run("title", "still here")

    assert listener.received == []
    assert first.received == []
    assert second.received == ["still here"]
