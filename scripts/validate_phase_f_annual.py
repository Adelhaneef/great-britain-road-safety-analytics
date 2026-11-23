
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
CARDS = ROOT / "docs" / "phase_f_finding_cards"

# Verified Phase F3 values:
# year: (total casualties, KSI casualties)
EXPECTED = {
    "F-01": [(37946, 7441), (35093, 7097), (34664, 7532)],
    "F-02": [(12363, 3555), (12118, 3490), (12086, 3626)],
    "F-03": [(13001, 3100), (12106, 3029), (11297, 2961)],
    "F-04": [(10087, 1816), (11054, 2206), (11943, 2548)],
    "F-05": [(4210, 1272), (4182, 1242), (4250, 1420)],
    "F-06": [(5360, 1212), (5202, 1191), (5198, 1262)],
    "F-07": [(5102, 877), (4824, 910), (4994, 945)],
    "F-08": [(3835, 766), (4166, 952), (4357, 978)],
    "F-09": [(2939, 757), (2998, 788), (2963, 812)],
    "F-10": [(3703, 644), (3420, 564), (3338, 626)],
}

# Match Markdown annual table rows.
PATTERN = re.compile(
    r"^\|\s*(2023|2024|2025)\s*\|"
    r"\s*([\d,]+)\s*\|"
    r"\s*([\d,]+)\s*\|"
    r"\s*([\d.]+)%\s*\|",
    re.MULTILINE,
)


def validate_card(candidate_id, expected):
    path = CARDS / f"{candidate_id}.md"

    if not path.is_file():
        return ["File missing"]

    content = path.read_text(encoding="utf-8")
    matches = PATTERN.findall(content)
    errors = []

    if len(matches) != 3:
        return [f"Expected 3 annual rows, found {len(matches)}"]

    actual = {}

    for year, casualties, ksi, share in matches:
        if year in actual:
            errors.append(f"Duplicate year: {year}")

        actual[year] = (
            int(casualties.replace(",", "")),
            int(ksi.replace(",", "")),
            float(share),
        )

    for year, (expected_casualties, expected_ksi) in zip(
        (2023, 2024, 2025), expected
    ):
        key = str(year)

        if key not in actual:
            errors.append(f"Missing year: {year}")
            continue

        casualties, ksi, share = actual[key]

        if casualties != expected_casualties:
            errors.append(f"{year}: casualty count mismatch")

        if ksi != expected_ksi:
            errors.append(f"{year}: KSI count mismatch")

        calculated_share = round(
            100 * expected_ksi / expected_casualties, 2
        )

        if abs(share - calculated_share) > 0.005:
            errors.append(
                f"{year}: KSI share expected "
                f"{calculated_share}%, found {share}%"
            )

    return errors


def main():
    passed = 0

    print("\nPHASE F5 - ANNUAL EVIDENCE AUDIT")
    print("--------------------------------")

    for candidate_id, expected in EXPECTED.items():
        errors = validate_card(candidate_id, expected)

        if errors:
            print(f"{candidate_id}: REVIEW")
            for error in errors:
                print(f"  {error}")
        else:
            print(f"{candidate_id}: PASS")
            passed += 1

    print(f"\nCards passed: {passed}/10")

    if passed == 10:
        print("ANNUAL EVIDENCE AUDIT: PASSED")
    else:
        print("ANNUAL EVIDENCE AUDIT: REVIEW REQUIRED")


if __name__ == "__main__":
    main()
