---
title: Python lists
topic: python
updated: 2026-03-02
---
## Making a list
Square brackets make a list: songs = ["a", "b"]. append() adds one item to the end.

## Slicing
items[1:3] gives a new list with items 1 and 2. The end index is left out.

## Mutable default arguments
A default value is made once, when def runs. So def add(x, seen=[]) shares one list between calls and it keeps growing. Use seen=None and make a new list inside.
