"""Core implementation of a disjoint-set-union (union-find) structure.

The structure maintains a partition of the integers ``0 .. n - 1`` into
non-overlapping sets.  Two operations are supported:

``find(x)``
    Return the representative of the set containing ``x``.

``union(x, y)``
    Merge the sets containing ``x`` and ``y``.

Both operations use union by size and path compression, giving amortised
``O(alpha(n))`` time per operation, where ``alpha`` is the inverse Ackermann
function.

Why a class and not module-level functions?  A disjoint-set structure owns
mutable state (the parent and size arrays).  Bundling that state with the
operations makes the lifetime explicit and lets callers create independent
structures without global state.
"""

from __future__ import annotations

from typing import List


class DisjointSetUnion:
    """A union-find structure over the integers ``0 .. n - 1``.

    Parameters
    ----------
    n:
        The number of elements.  Must be a non-negative integer.

    Raises
    ------
    TypeError
        If ``n`` is not an integer.
    ValueError
        If ``n`` is negative.

    Examples
    --------
    >>> dsu = DisjointSetUnion(3)
    >>> dsu.union(0, 1)
    True
    >>> dsu.connected(0, 1)
    True
    >>> dsu.connected(0, 2)
    False
    """

    __slots__ = ("_parent", "_size", "_n")

    def __init__(self, n: int) -> None:
        if isinstance(n, bool) or not isinstance(n, int):
            raise TypeError(f"n must be an int, got {type(n).__name__}")
        if n < 0:
            raise ValueError(f"n must be non-negative, got {n}")
        self._n = n
        # Initially every element is its own parent (its own set).
        self._parent: List[int] = list(range(n))
        # Size of the tree rooted at each representative.  We only read this
        # for representatives, but keeping the array full-length avoids an
        # extra indirection during union.
        self._size: List[int] = [1] * n

    def __len__(self) -> int:
        """Return the number of elements in the structure."""
        return self._n

    def __repr__(self) -> str:
        return f"DisjointSetUnion(n={self._n})"

    def _check(self, x: int) -> None:
        if isinstance(x, bool) or not isinstance(x, int):
            raise TypeError(f"element must be an int, got {type(x).__name__}")
        if not 0 <= x < self._n:
            raise IndexError(f"element {x} out of range 0..{self._n - 1}")

    def find(self, x: int) -> int:
        """Return the representative of the set containing ``x``.

        The representative is the root of ``x``'s tree.  Path compression
        flattens the tree as we walk up, so repeated calls are cheap.

        Raises
        ------
        TypeError
            If ``x`` is not an integer.
        IndexError
            If ``x`` is outside ``0 .. n - 1``.
        """
        self._check(x)
        parent = self._parent
        root = x
        # Walk to the root.
        while parent[root] != root:
            root = parent[root]
        # Second pass: point every node on the path directly at the root.
        while parent[x] != root:
            nxt = parent[x]
            parent[x] = root
            x = nxt
        return root

    def union(self, x: int, y: int) -> bool:
        """Merge the sets containing ``x`` and ``y``.

        Returns ``True`` if the two elements were in different sets and are
        now merged, ``False`` if they were already in the same set.

        Union by size keeps trees shallow: the smaller tree is attached under
        the larger one's root.

        Raises
        ------
        TypeError
            If either argument is not an integer.
        IndexError
            If either argument is outside ``0 .. n - 1``.
        """
        rx = self.find(x)
        ry = self.find(y)
        if rx == ry:
            return False
        # Attach the smaller tree under the larger one.
        if self._size[rx] < self._size[ry]:
            rx, ry = ry, rx
        self._parent[ry] = rx
        self._size[rx] += self._size[ry]
        return True

    def connected(self, x: int, y: int) -> bool:
        """Return ``True`` if ``x`` and ``y`` are in the same set.

        Raises
        ------
        TypeError
            If either argument is not an integer.
        IndexError
            If either argument is outside ``0 .. n - 1``.
        """
        return self.find(x) == self.find(y)

    def size(self, x: int) -> int:
        """Return the number of elements in the set containing ``x``.

        Raises
        ------
        TypeError
            If ``x`` is not an integer.
        IndexError
            If ``x`` is outside ``0 .. n - 1``.
        """
        return self._size[self.find(x)]

    def groups(self) -> List[List[int]]:
        """Return the partition as a list of lists of elements.

        Each inner list contains the elements of one set.  The sets and the
        elements within each set are in ascending order, so the result is
        deterministic.  This is convenient for testing and for callers that
        need to enumerate the final partition.
        """
        buckets: List[List[int]] = [[] for _ in range(self._n)]
        for i in range(self._n):
            buckets[self.find(i)].append(i)
        return [b for b in buckets if b]
