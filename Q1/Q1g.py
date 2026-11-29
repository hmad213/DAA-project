def best_buy_sell_day(PS, i, j):
    # Base case
    if i == j:
        return (0, i + 1, i + 1)

    mid = (i + j) // 2

    # Divide
    left_side  = best_buy_sell_day(PS, i, mid)
    right_side = best_buy_sell_day(PS, mid + 1, j)

    # Index of minimum in the left half
    K = i
    for x in range(i, mid + 1):
        if PS[x] < PS[K]:
            K = x

    # Index of maximum in the right half
    M = mid + 1
    for x in range(mid + 1, j + 1):
        if PS[x] > PS[M]:
            M = x
    
    cross = (PS[M] - PS[K], K + 1, M + 1)

    # Combine
    return max(left_side, right_side, cross) 

def best_buy_sell_day_helper(prices):
    return best_buy_sell_day(prices, 0, len(prices) - 1)

# Example
if __name__ == "__main__":
    prices = [9, 11, 8, 5, 7, 10]
    result = best_buy_sell_day_helper(prices)
    print(f"Buy on day {result[1]}")
    print(f"Sell on day {result[2]}")
    print(f"Profit: {result[0]}")