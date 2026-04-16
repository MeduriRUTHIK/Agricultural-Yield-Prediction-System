def calculate_confidence(predicted, historical_avg):
    if historical_avg is None:
        return 75.0

    diff = abs(predicted - historical_avg)

    # simple realistic confidence estimation
    confidence = max(50, 95 - (diff * 0.01))

    return round(confidence, 2)


def calculate_yield_range(predicted):
    return [round(predicted * 0.9, 2), round(predicted * 1.1, 2)]
