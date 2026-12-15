import os
import sys
from math import gcd, isqrt

SMALL = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59,
         61, 67, 71, 73, 79, 83, 89, 97)


def is_prime(n):
    # Caller has stripped every prime factor up to 97, so n > 97 here.
    d = n - 1
    s = (d & -d).bit_length() - 1
    d >>= s
    # First 12 prime bases are deterministic well past 2**64.
    for a in SMALL[:12]:
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def pollard(n):
    c = 1
    while True:
        y = 2
        r = 1
        q = 1
        g = 1
        x = ys = 0
        while g == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                for _ in range(min(128, r - k)):
                    y = (y * y + c) % n
                    q = q * (x - y) % n
                g = gcd(q, n)
                k += 128
            r <<= 1
        if g == n:
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                g = gcd(x - ys, n)
        if g != n:
            return g
        c += 1


def factor(n, out):
    for p in SMALL:
        if p * p > n:
            if n > 1:
                out[n] = out.get(n, 0) + 1
            return
        while n % p == 0:
            out[p] = out.get(p, 0) + 1
            n //= p
    if is_prime(n):
        out[n] = out.get(n, 0) + 1
        return
    r = isqrt(n)
    if r * r == n:
        sub = {}
        factor(r, sub)
        for p, e in sub.items():
            out[p] = out.get(p, 0) + 2 * e
        return
    d = pollard(n)
    factor(d, out)
    factor(n // d, out)


def sigma(n):
    fac = {}
    factor(n, fac)
    total = 1
    for p, e in fac.items():
        total *= (pow(p, e + 1) - 1) // (p - 1)
    return total


def main():
    try:
        name = os.listdir("/input")[0]
        with open("/input/" + name) as f:
            data = f.read().split()
        out_path = "/output/" + name.rsplit(".", 1)[0] + ".out"
    except (FileNotFoundError, IndexError):
        data = sys.stdin.read().split()
        out_path = None
    if not data:
        return
    nums = [int(x) for x in data[1:1 + int(data[0])]]
    cache = {}
    lines = []
    for n in nums:
        if n not in cache:
            cache[n] = str(sigma(n))
        lines.append(cache[n])
    text = "\n".join(lines) + "\n"
    if out_path:
        with open(out_path, "w") as f:
            f.write(text)
    else:
        sys.stdout.write(text)


if __name__ == "__main__":
    main()
