W = {169: ([1,2,5,6,13,15,33,49,55,70,72,79,84], 87),
     170: ([1,2,4,11,31,45,49,57,62,68,73,81,85], 88),
     188: ([1,4,15,17,28,31,51,57,72,82,89,90,94], 89)}
for N, (A, v) in W.items():
    assert len(set(A)) == 13 and 1 <= min(A) and max(A) <= N and 13**2 <= N < 14**2
    got = len({a + b for a in A for b in A if a + b <= N})
    print(N, got, "OK" if got == v else "FAIL"); assert got == v
