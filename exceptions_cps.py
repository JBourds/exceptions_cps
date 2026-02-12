"""
exceptions_cps.py

File showing how you can use CPS to model exceptions.
"""
import sys
from dataclasses import dataclass


def default_handler(e):
    print(f"Uncaught: {e}", file=sys.stderr)
    sys.exit(1)

def raise_cps(e, handler):
    return handler(e)


def try_cps(body, exc_type, handler, cont, parent):
    """
    Install a local handler which can catch one exception type. If an exception
    doesn't match, use the parent handler.
    """
    def local_handler(e):
        if isinstance(e, exc_type):
            return handler(e, cont, parent)
        return parent(e)
    return body(cont, local_handler)

@dataclass
class IndexError:
    index: int
    size: int
    items: list


def safe_get(lst: list, i: int):
    """
    Bounds-checked retrieval of list item.

    @param lst: List of items.
    @param i: Index.
    """
    # return a thunk which only needs to be called with continuation and hanler
    def computation(cont, handler):
        if i < 0 or i >= len(lst):
            return raise_cps(IndexError(i, len(lst), lst), handler)
        return cont(lst[i])
    return computation


def print_cont(x):
    print("value:", x)


if __name__ == "__main__":
    # return None if the index is invalid
    try_cps(
        safe_get([10, 20, 30], 1),
        IndexError,
        lambda e, cont, parent: cont(None),
        print_cont,
        default_handler,
    )

    # copy Javascript and simply make the list longer if we have an index error
    try_cps(
        safe_get([10, 20, 30], 5),
        IndexError,
        lambda e, cont, parent: (
            e.items.extend([None] * (abs(e.index) - e.size + 1)),
            safe_get(e.items, e.index)(cont, parent),
        )[1],
        print_cont,
        default_handler,
    )

    # nested exception which has the parent catch the exception and print 777
    try_cps(
        lambda cont, handler: try_cps(
            safe_get([10, 20, 30], 5),
            IndexError,
            lambda e, cont, parent: parent(e),
            cont,
            handler,
        ),
        IndexError,
        lambda e, cont, parent: cont(777),
        print_cont,
        default_handler,
    )
