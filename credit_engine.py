def analyse_credit(card_limit, card_balance, missed_payments, loan_balance, monthly_income):
    """Educational heuristic only. It is not a CIBIL or bureau score calculation."""
    utilisation = (card_balance / card_limit * 100) if card_limit else 0
    score = 780
    score -= min(utilisation * 1.1, 330)
    score -= min(missed_payments * 45, 180)
    if monthly_income > 0:
        debt_ratio = loan_balance / (monthly_income * 12)
        score -= min(debt_ratio * 60, 80)
    score = max(300, min(900, round(score)))
    if score >= 750:
        rating, tone = "Strong", "good"
    elif score >= 650:
        rating, tone = "Fair", "fair"
    else:
        rating, tone = "Needs attention", "low"

    tips = []
    if missed_payments:
        tips.append({
            "title": "Build a clean payment streak",
            "detail": "Set reminders or enable auto-pay for at least the minimum due. Pay on time consistently; payment history matters.",
            "tag": "High priority"
        })
    else:
        tips.append({
            "title": "Protect your on-time payment record",
            "detail": "Keep paying every bill by its due date. A calendar reminder a few days early can help.",
            "tag": "Keep doing"
        })
    if utilisation > 30:
        tips.append({
            "title": "Bring card utilisation below 30%",
            "detail": f"Your reported card balance is {utilisation:.1f}% of its limit. Consider paying down the balance and avoiding unnecessary new spending.",
            "tag": "High priority"
        })
    else:
        tips.append({
            "title": "Keep utilisation comfortably low",
            "detail": f"Your current utilisation is {utilisation:.1f}%. Staying below 30%, and lower where practical, is a useful habit.",
            "tag": "Good habit"
        })
    if loan_balance > monthly_income * 6:
        tips.append({
            "title": "Review your outstanding debt",
            "detail": "List loan balances, interest rates and EMIs. Prioritise expensive debt while keeping all required payments current.",
            "tag": "Plan ahead"
        })
    else:
        tips.append({
            "title": "Review your credit report",
            "detail": "Check your credit report periodically for incorrect accounts, unfamiliar enquiries or payment entries, and raise disputes with the bureau or lender if needed.",
            "tag": "Monthly check"
        })

    return {
        "score": score,
        "rating": rating,
        "tone": tone,
        "utilisation": round(utilisation, 1),
        "available_credit": max(0, card_limit - card_balance),
        "tips": tips,
        "score_note": "This is an illustrative educational indicator based on the details entered, not an official credit score or a prediction of a bureau score."
    }
