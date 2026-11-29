def unimodal_peak(A):
    left = 0
    right = len(A) - 1  

    while left < right:
        mid = (left + right) // 2

        if right - left <= 1:
            if A[left] > A[right]:
                return left
            else:
                return right

        if A[mid] < A[mid + 1]:
            left = mid + 1     # peak lies on the right side
        else:
            right = mid         # peak lies at mid or on the left side

    return left

if __name__ == "__main__":
    print(unimodal_peak([1, 3, 8, 12, 9, 4, 2]))