def dec(s):
    b = [ord(ch) - 63 for ch in s.strip()]; n = b[0]; bits = []
    for x in b[1:]:
        for k in range(5, -1, -1): bits.append((x >> k) & 1)
    adj = [0] * n; t = 0
    for j in range(1, n):
        for i in range(j):
            if bits[t]: adj[i] |= 1 << j; adj[j] |= 1 << i
            t += 1
    return n, adj
def enc(n, adj):
    bits = []
    for j in range(1, n):
        for i in range(j): bits.append(adj[i] >> j & 1)
    while len(bits) % 6: bits.append(0)
    return chr(n + 63) + ''.join(chr(63 + int(''.join(map(str, bits[i:i + 6])), 2)) for i in range(0, len(bits), 6))
def read_adj(fn):
    L = open(fn).read().split(); n = int(L[0]); return n, [int(L[1 + i][::-1], 2) for i in range(n)]
def remainder(n, adj, v):
    keep = [u for u in range(n) if u != v and not adj[v] >> u & 1]
    a = [sum(1 << j for j, w in enumerate(keep) if adj[u] >> w & 1) for u in keep]
    return len(keep), a
