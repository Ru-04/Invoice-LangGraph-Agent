def aggregate_confidence(confidence_scores: dict) -> float:
    
    if not confidence_scores:
        return 0.0

    return round(sum(confidence_scores.values()) / len(confidence_scores), 2)
