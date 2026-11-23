
from pathlib import Path
import re

PROJECT_ROOT = Path(__file__).resolve().parents[1]
CARDS_DIR = PROJECT_ROOT / "docs" / "phase_f_finding_cards"

# Verified Phase F2 shortlist values.
# Order: collisions, casualties, KSI casualties.
EXPECTED = {
    "F-01": (89644, 107703, 22070),
    "F-02": (24780, 36567, 10671),
    "F-03": (29335, 36404, 9090),
    "F-04": (29571, 33084, 6570),
    "F-05": (8370, 12642, 3934),
    "F-06": (11228, 15760, 3665),
    "F-07": (9698, 14920, 2732),
    "F-08": (10696, 12358, 2696),
    "F-09": (5924, 8900, 2357),
    "F-10": (8290, 10461, 1834),
}

METRICS = (
    (
        "collisions",
        r"Collisions"
    ),
    (
        "casualties",
        r"(?:Total )?casualties"
    ),
    (
        "ksi",
        r"(?:Fatal and serious casualties \(KSI\)|KSI casualties(?: \(fatal or serious\))?)"
    ),
)

def extract_number(text, label_pattern):
    pattern = (
        rf"(?im)^\|\s*{label_pattern}\s*\|"
        rf"\s*([\d,]+)\s*\|"
    )

    matches = re.findall(pattern, text)

    if len(matches) != 1:
        return None

    return int(matches[0].replace(",", ""))


def validate_card(candidate_id, expected):
    file_path = CARDS_DIR / f"{candidate_id}.md"

    if not file_path.is_file():
        return ["File missing"]

    content = file_path.read_text(encoding="utf-8")

    errors = []

    for (metric_name, label_pattern), expected_value in zip(
        METRICS, expected
    ):
        actual = extract_number(content, label_pattern)

        if actual is None:
            errors.append(
                f"{metric_name}: missing or ambiguous table value"
            )
        elif actual != expected_value:
            errors.append(
                f"{metric_name}: expected {expected_value}, "
                f"found {actual}"
            )

    return errors


def main():
    passed = 0

    print("\nPHASE F5 — NUMERICAL EVIDENCE AUDIT")
    print("-----------------------------------")

    for candidate_id, expected in EXPECTED.items():
        errors = validate_card(candidate_id, expected)

        if not errors:
            print(f"{candidate_id}: PASS")
            passed += 1
        else:
            print(f"{candidate_id}: REVIEW")
            for error in errors:
                print(f"  {error}")

    print("\nSUMMARY")
    print("-------")
    print(f"Cards passed: {passed} / {len(EXPECTED)}")

    if passed == len(EXPECTED):
        print("NUMERICAL AUDIT: PASSED")
    else:
        print("NUMERICAL AUDIT: REVIEW REQUIRED")


if __name__ == "__main__":
    main()
