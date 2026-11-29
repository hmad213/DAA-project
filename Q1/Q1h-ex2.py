def count_significant_inversions(A):
    n = len(A)
    if n <= 1:
        return A, 0

    # Divide
    mid = n // 2
    left, x = count_significant_inversions(A[:mid])
    right, y = count_significant_inversions(A[mid:])

    # Conquer
    i = 0
    j = 0
    for v in left:                         # left in increasing order
        while j < len(right) and v > 2 * right[j]:
            j += 1
        i += j

    # Combine
    S = merge(left, right)
    return S, x + y + i


def merge(left, right):
    result = []
    i = j = 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1
    if i < len(left):
        result.append(left[i])
        i += 1
    if j < len(right):
        result.append(right[j])
        j += 1
    return result


if __name__ == "__main__":
    A = [5, 2, 6, 1, 3]
    sorted_A, count = count_significant_inversions(A)
    print("Sorted:", sorted_A)
    print("Significant inversions:", count)