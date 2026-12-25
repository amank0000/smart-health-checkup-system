def calculate_bmi(height_cm, weight_kg):
    """Return BMI and a general adult BMI category; not a diagnosis."""
    height_m = height_cm / 100.0
    bmi = weight_kg / (height_m * height_m)
    if bmi < 18.5:
        category = "Below the commonly used adult reference range"
    elif bmi < 25:
        category = "Within the commonly used adult reference range"
    elif bmi < 30:
        category = "Above the commonly used adult reference range"
    else:
        category = "Well above the commonly used adult reference range"
    return round(bmi, 1), category


def analyze_health(selected_ids, knowledge_base, temperature=None, heart_rate=None,
                   systolic_bp=None, diastolic_bp=None, bmi_category="Not calculated"):
    selected = [item for item in knowledge_base if item["id"] in selected_ids]
    measurements = []
    if temperature is not None:
        if temperature >= 38:
            measurements.append("The entered temperature is elevated (38°C or above). Consider monitoring it and seeking clinical advice if it persists or you feel unwell.")
        else:
            measurements.append("The entered temperature is below 38°C.")
    if heart_rate is not None:
        measurements.append("Heart rate is recorded for tracking. A single reading can vary with activity, stress, and other factors.")
    if systolic_bp is not None:
        measurements.append("Blood pressure is recorded as entered. One reading alone cannot establish a health condition; repeat measurements correctly and discuss concerning readings with a clinician.")
    if not measurements:
        measurements.append("No optional temperature, heart-rate, or blood-pressure measurements were supplied.")
    suggestions = [
        "Drink water regularly and aim for balanced meals.",
        "Keep a consistent sleep routine and include suitable physical activity.",
        "Track symptoms and measurements over time rather than relying on a single reading.",
        "Contact a qualified healthcare professional for persistent, worsening, or worrying symptoms."
    ]
    if not selected:
        summary = "No symptoms were selected. This checkup is a baseline record of your measurements."
    else:
        summary = "The selected symptoms are listed below with general educational information. They do not identify a disease."
    return {
        "summary": summary,
        "symptoms": selected,
        "measurements": measurements,
        "bmi_category": bmi_category,
        "suggestions": suggestions
    }
