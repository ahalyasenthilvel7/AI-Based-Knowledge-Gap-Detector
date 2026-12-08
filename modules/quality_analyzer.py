
import re


def analyze_quality(sections):

    results = []

    for section in sections:

        text = section["content"]

        sentences = re.split(
            r'[.!?]+',
            text
        )

        sentences = [
            sentence.strip()
            for sentence in sentences
            if sentence.strip()
        ]

        words = text.split()

        avg_sentence_length = (
            len(words) / max(len(sentences), 1)
        )

        if avg_sentence_length > 30:
            readability = "Difficult"
        elif avg_sentence_length > 18:
            readability = "Moderate"
        else:
            readability = "Easy"

        results.append({
            "section": section["heading"],
            "word_count": len(words),
            "sentence_count": len(sentences),
            "average_sentence_length": round(
                avg_sentence_length, 2
            ),
            "readability": readability
        })

    return results


def check_prerequisites(gap_results):

    positions = {
        result["concept"]: index
        for index, result in enumerate(gap_results)
    }

    warnings = []

    for result in gap_results:

        if result["status"] == "Missing":
            continue

        for prerequisite in result["prerequisites"]:

            if prerequisite not in positions:
                continue

            prerequisite_result = gap_results[
                positions[prerequisite]
            ]

            if prerequisite_result["status"] == "Missing":
                warnings.append(
                    f"{result['concept']} uses a concept "
                    f"whose prerequisite {prerequisite} is missing."
                )

    return warnings
