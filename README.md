# simple_disjoint_set_union

Maintains a collection of non-overlapping sets over the integers `0 .. n - 1`,
with efficient union and find operations.

```python
from simple_disjoint_set_union import DisjointSetUnion

dsu = DisjointSetUnion(4)
dsu.union(0, 1)
dsu.union(2, 3)
assert dsu.connected(0, 1)
assert not dsu.connected(0, 2)
assert dsu.size(1) == 2
assert dsu.groups() == [[0, 1], [2, 3]]
```

## Why this exists

A disjoint-set-union structure answers the question "are these two things in
the same group?" after a sequence of merges.  The naive approach — re-scanning
a list of groups on every merge — is quadratic in the number of unions.  This
library uses union by size plus path compression, which gives amortised
`O(alpha(n))` per operation and is fast enough for the usual competitive
programming and graph-connectivity workloads.

The trade-off: the elements are fixed at construction time.  There is no
`add` or `remove`; if you need a growing universe, allocate the maximum size
up front.  That restriction is what lets the parent and size arrays be plain
lists and keeps the implementation small.

## API

- `DisjointSetUnion(n)` — create a structure over `0 .. n - 1`.
- `len(dsu)` — number of elements.
- `find(x)` — representative of `x`'s set.
- `union(x, y)` — merge the sets containing `x` and `y`; returns `True` if a
  merge happened, `False` if they were already together.
- `connected(x, y)` — `True` if `x` and `y` are in the same set.
- `size(x)` — number of elements in `x`'s set.
- `groups()` — the partition as a list of sorted lists, ordered by their
  smallest element.

## Edge cases

- `DisjointSetUnion(0)` is valid and empty; `groups()` returns `[]`.
- Out-of-range elements raise `IndexError`; non-integer elements raise
  `TypeError`.  Booleans are rejected even though `bool` is a subclass of
  `int`, because passing `True` where an index is expected is almost always a
  bug.
- `groups()` sorts both the groups and the elements inside each group, so its
  output is deterministic and safe to compare in tests.

## Design notes

The window stores values eagerly rather than keeping running aggregates. Running
sums drift with floating point over long streams, and recomputing from a small
buffer is cheap enough that the drift is not worth the speed.

## Limitations

Values are coerced to floats, so very large integers lose precision. If you need
exact integer aggregates over a window, this is the wrong tool.

## Performance

The window keeps a bounded buffer, so `push` is constant time and memory does not
grow with the length of the stream. `peak` and `trough` are linear in the window
size, which is the trade that keeps `push` cheap.

