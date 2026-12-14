import bisect

ints = [(i * 17) & 0xFF for i in range(100)]
ints.sort()

assert bisect.bisect(ints, 90) == 36
assert bisect.bisect_left(ints, 90) == 36
assert bisect.bisect_right(ints, 90) == 36

insort = []
insort_left = []
insort_right = []
for i in range(100):
    n = (i * 17) & 0xFF
    bisect.insort(insort, n)
    bisect.insort_left(insort_left, n)
    bisect.insort_right(insort_right, n)

assert ints == insort
assert ints == insort_left
assert ints == insort_right
