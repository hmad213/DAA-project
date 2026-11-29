# class required for the question. Stores sorted data and has a query function.
class Database:
    def __init__(self, data):
        self.data = sorted(data)

    def query(self, i):
        return self.data[i - 1]


def median(A, B, n):
    return kth_smallest(A, B, n, 0, 0, n)


def kth_smallest(A, B, n, a, b, k):
    while True:
        if a == n:
            return B.query(b + k)
        if b == n:
            return A.query(a + k)
        if k == 1:
            return min(A.query(a + 1), B.query(b + 1))

        # step size: k/2, but never go past the end of either database
        i = min(k // 2, n - a, n - b)

        if A.query(a + i) < B.query(b + i):
            a += i                       # first i of A can't hold the answer
        else:
            b += i                       # first i of B can't hold the answer
        k -= i

if __name__ == "__main__":
    A = Database([1, 3, 5, 7, 9])
    B = Database([2, 4, 6, 8, 10])
    print("Median:", median(A, B, 5))