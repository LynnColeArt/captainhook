# Current state

## Removing action and filter callbacks

`Hooks.remove_action` and `Filters.remove_filter` accept a fresh lookup of a
registered Python bound method or bound built-in method (for example,
`listener.receive` or `events.append`). Previously, only reusing the exact
method wrapper passed at registration worked. Removal applies to all matching
registrations on the named hook or filter, not to other methods or receivers.
Other callable objects still match by identity; their custom equality or
class attribute is not inspected.
