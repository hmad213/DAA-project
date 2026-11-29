
def majority_card(A):
    n = len(A)

    # base cases
    if n == 0:
        return None
    if n == 1:
        return A[0]
    if n == 2:
        if A[0] == A[1]:
            return A[0]
        return None

    # Divide
    mid = n // 2
    B = A[:mid]
    C = A[mid:]

    # a majority of A must be a majority of at least one half
    candidates = [majority_card(B), majority_card(C)]

    for c in candidates:
        if c is not None:
            count = 0
            for card in A:
                if card == c:
                    count += 1
            if count > n // 2:
                return c

    return None


if __name__ == "__main__":
    cards = ["X", "Y", "X", "X", "Z", "X", "Y"]
    result = majority_card(cards)
    if result is None:
        print("No majority card")
    else:
        print("Majority card:", result)