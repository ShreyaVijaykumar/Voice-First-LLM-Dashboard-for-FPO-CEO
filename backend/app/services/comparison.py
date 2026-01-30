def compare_prices(local_price, govt_price):
    diff = local_price - govt_price
    percentage = (diff / govt_price) * 100 if govt_price else 0

    return {
        "difference": round(diff, 2),
        "percentage_difference": round(percentage, 2)
    }
