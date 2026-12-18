
import json
import re
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

from extraction.recipe_generator import generate_recipe_with_validation
from extraction.ollama_provider import OllamaProvider
from multilingual.ingredient_dictionary import INGREDIENTS


BASE_DIR = Path(__file__).resolve().parent
DATASET_PATH = BASE_DIR / "test_data" / "evaluation_dataset.json"


# --------------------------------------------------
# NORMALIZATION
# --------------------------------------------------

def normalize(value):
    """Normalize text while preserving Unicode characters."""

    if value is None:
        return None

    value = str(value).casefold().strip()

    # Replace punctuation with spaces.
    value = "".join(
        " " if unicodedata.category(char).startswith("P") else char
        for char in value
    )

    value = re.sub(r"\s+", " ", value)

    return value.strip()


def canonicalize_ingredient(name, language_code):
    """
    Convert known ingredient aliases into canonical names.

    Unknown regional ingredients are preserved using their
    normalized original names. They are not automatically rejected.
    """

    normalized_name = normalize(name)

    if not normalized_name:
        return normalized_name

    for canonical_name, translations in INGREDIENTS.items():

        aliases = translations.get(language_code, [])

        for alias in aliases:

            if normalized_name == normalize(alias):
                return canonical_name

    return normalized_name


def normalize_field(value):
    """Normalize quantities and units for comparison."""
    return normalize(value)


# --------------------------------------------------
# DATASET
# --------------------------------------------------

def load_dataset():

    if not DATASET_PATH.exists():
        raise FileNotFoundError(
            f"Evaluation dataset not found: {DATASET_PATH}"
        )

    with open(DATASET_PATH, "r", encoding="utf-8") as file:
        dataset = json.load(file)

    if not isinstance(dataset, list):
        raise ValueError("Evaluation dataset must be a list.")

    return dataset


# --------------------------------------------------
# INGREDIENT EVALUATION
# --------------------------------------------------

def ingredient_record(item, language_code):
    """Create a comparable representation of an ingredient."""

    return (
        canonicalize_ingredient(
            item["name"],
            language_code
        ),
        normalize_field(item.get("quantity")),
        normalize_field(item.get("unit")),
        bool(item.get("is_approximate", False)),
    )


def evaluate_ingredients(expected, predicted, language_code):

    expected_by_name = defaultdict(list)
    predicted_by_name = defaultdict(list)

    for ingredient in expected:

        name = canonicalize_ingredient(
            ingredient["name"],
            language_code
        )

        expected_by_name[name].append(ingredient)

    for ingredient in predicted:

        name = canonicalize_ingredient(
            ingredient["name"],
            language_code
        )

        predicted_by_name[name].append(ingredient)

    expected_names = Counter(
        canonicalize_ingredient(
            item["name"],
            language_code
        )
        for item in expected
    )

    predicted_names = Counter(
        canonicalize_ingredient(
            item["name"],
            language_code
        )
        for item in predicted
    )

    matched_names = expected_names & predicted_names

    true_positives = sum(matched_names.values())

    false_positives = sum(
        (predicted_names - expected_names).values()
    )

    false_negatives = sum(
        (expected_names - predicted_names).values()
    )

    field_results = {
        "quantity": {"correct": 0, "total": 0},
        "unit": {"correct": 0, "total": 0},
        "is_approximate": {"correct": 0, "total": 0},
    }

    complete_records_correct = 0

    # Compare repeated ingredients in their occurrence order.
    for name, matched_count in matched_names.items():

        expected_items = expected_by_name[name]
        predicted_items = predicted_by_name[name]

        for index in range(matched_count):

            expected_item = expected_items[index]
            predicted_item = predicted_items[index]

            record_correct = True

            for field in field_results:

                field_results[field]["total"] += 1

                expected_value = expected_item.get(field)
                predicted_value = predicted_item.get(field)

                if field == "is_approximate":

                    correct = (
                        bool(expected_value)
                        == bool(predicted_value)
                    )

                else:

                    correct = (
                        normalize_field(expected_value)
                        == normalize_field(predicted_value)
                    )

                if correct:
                    field_results[field]["correct"] += 1
                else:
                    record_correct = False

            if record_correct:
                complete_records_correct += 1

    missing = list(
        (expected_names - predicted_names).elements()
    )

    extra = list(
        (predicted_names - expected_names).elements()
    )

    # End-to-end exact ingredient record evaluation.
    expected_records = Counter(
        ingredient_record(item, language_code)
        for item in expected
    )

    predicted_records = Counter(
        ingredient_record(item, language_code)
        for item in predicted
    )

    matched_records = expected_records & predicted_records

    record_tp = sum(matched_records.values())

    record_fp = sum(
        (predicted_records - expected_records).values()
    )

    record_fn = sum(
        (expected_records - predicted_records).values()
    )

    return {
        "true_positives": true_positives,
        "false_positives": false_positives,
        "false_negatives": false_negatives,

        "field_results": field_results,

        "complete_records_correct": complete_records_correct,

        "record_metrics": {
            "true_positives": record_tp,
            "false_positives": record_fp,
            "false_negatives": record_fn,
        },

        "missing_ingredients": missing,
        "extra_ingredients": extra,

        "expected_ingredients": expected,
        "predicted_ingredients": predicted,
    }


# --------------------------------------------------
# COOKING STEP EVALUATION
# --------------------------------------------------

def evaluate_steps(expected, predicted):

    expected_steps = [
        normalize(step)
        for step in expected
    ]

    predicted_steps = [
        normalize(step["instruction"])
        for step in predicted
    ]

    matched = Counter(expected_steps) & Counter(predicted_steps)

    return {
        "expected_count": len(expected_steps),
        "predicted_count": len(predicted_steps),
        "exact_matches": sum(matched.values()),

        "order_correct": (
            expected_steps == predicted_steps
        ),

        "expected_steps": expected,

        "predicted_steps": [
            step["instruction"]
            for step in predicted
        ],
    }


# --------------------------------------------------
# METRICS
# --------------------------------------------------

def calculate_metrics(tp, fp, fn):

    precision = (
        tp / (tp + fp)
        if tp + fp else 0.0
    )

    recall = (
        tp / (tp + fn)
        if tp + fn else 0.0
    )

    f1 = (
        2 * precision * recall / (precision + recall)
        if precision + recall else 0.0
    )

    return {
        "precision": precision,
        "recall": recall,
        "f1": f1,
    }


def percentage(correct, total):

    return (
        correct / total * 100
        if total else 0.0
    )


# --------------------------------------------------
# EVIDENCE EVALUATION
# --------------------------------------------------

def count_ingredient_evidence(evidence):

    ingredient_counts = Counter()
    quantity_counts = Counter()

    for item in evidence:

        name_result = item.get(
            "ingredient_evidence", {}
        )

        quantity_result = item.get(
            "quantity_evidence", {}
        )

        ingredient_counts[
            name_result.get("status", "unknown")
        ] += 1

        quantity_counts[
            quantity_result.get("status", "unknown")
        ] += 1

    return ingredient_counts, quantity_counts


# --------------------------------------------------
# RECIPE EVALUATION
# --------------------------------------------------

def evaluate_recipe(case, provider):

    expected = case["expected"]

    result = generate_recipe_with_validation(
        transcript=case["transcript"],
        language_code=case["language"],
        provider=provider,
    )

    recipe = result["recipe"]

    predicted_ingredients = [
        item.model_dump()
        for item in recipe.ingredients
    ]

    predicted_steps = [
        item.model_dump()
        for item in recipe.steps
    ]

    ingredient_results = evaluate_ingredients(
        expected["ingredients"],
        predicted_ingredients,
        case["language"],
    )

    step_results = evaluate_steps(
        expected["steps"],
        predicted_steps,
    )

    recipe_name_correct = (
        normalize(expected["recipe_name"])
        == normalize(recipe.recipe_name)
    )

    return {
        "id": case["id"],
        "language": case["language"],

        "expected_recipe_name": expected["recipe_name"],
        "predicted_recipe_name": recipe.recipe_name,

        "recipe_name_correct": recipe_name_correct,

        "ingredient_results": ingredient_results,
        "step_results": step_results,

        "ingredient_evidence": result["evidence_validation"],
        "step_evidence": result["step_validation"],
    }


# --------------------------------------------------
# DISPLAY HELPERS
# --------------------------------------------------

def print_field_metrics(results):

    for field, values in results.items():

        score = percentage(
            values["correct"],
            values["total"],
        )

        print(
            f"  {field}: "
            f"{values['correct']}/{values['total']} "
            f"({score:.2f}%)"
        )


def print_ingredient_diagnostics(ingredients):

    print("\nEXPECTED INGREDIENTS:")

    for item in ingredients["expected_ingredients"]:

        print(
            f"  {item['name']} | "
            f"Quantity: {item.get('quantity')} | "
            f"Unit: {item.get('unit')} | "
            f"Approximate: {item.get('is_approximate')}"
        )

    print("\nPREDICTED INGREDIENTS:")

    for item in ingredients["predicted_ingredients"]:

        print(
            f"  {item['name']} | "
            f"Quantity: {item.get('quantity')} | "
            f"Unit: {item.get('unit')} | "
            f"Approximate: {item.get('is_approximate')}"
        )

    print("\nINGREDIENT DIFFERENCES:")

    print(
        "  Missing ingredients:",
        ingredients["missing_ingredients"] or "None"
    )

    print(
        "  Extra ingredients:",
        ingredients["extra_ingredients"] or "None"
    )


def print_step_diagnostics(steps):

    print("\nEXPECTED COOKING STEPS:")

    for index, step in enumerate(
        steps["expected_steps"],
        start=1
    ):
        print(f"  {index}. {step}")

    print("\nPREDICTED COOKING STEPS:")

    for index, step in enumerate(
        steps["predicted_steps"],
        start=1
    ):
        print(f"  {index}. {step}")

    print("\nSTEP COMPARISON:")

    total = max(
        len(steps["expected_steps"]),
        len(steps["predicted_steps"]),
    )

    for index in range(total):

        expected = (
            steps["expected_steps"][index]
            if index < len(steps["expected_steps"])
            else "<MISSING>"
        )

        predicted = (
            steps["predicted_steps"][index]
            if index < len(steps["predicted_steps"])
            else "<MISSING>"
        )

        match = normalize(expected) == normalize(predicted)

        print(
            f"  Step {index + 1}: "
            f"{'MATCH' if match else 'DIFFERENT'}"
        )

        print(f"    Expected:  {expected}")
        print(f"    Predicted: {predicted}")


def print_evidence_details(result):

    print("\nINGREDIENT EVIDENCE DETAILS:")

    for item in result["ingredient_evidence"]:

        name_result = item.get(
            "ingredient_evidence", {}
        )

        quantity_result = item.get(
            "quantity_evidence", {}
        )

        print(f"  Ingredient: {item.get('ingredient')}")

        print(
            "    Name evidence:",
            name_result.get("status", "unknown")
        )

        print(
            "    Quantity evidence:",
            quantity_result.get("status", "unknown")
        )

    print("\nSTEP EVIDENCE DETAILS:")

    for item in result["step_evidence"]:

        print(
            f"  Step {item.get('step_number')}: "
            f"{item.get('status', 'unknown')}"
        )

        print(
            f"    Instruction: {item.get('instruction')}"
        )

        print(
            f"    Evidence: {item.get('evidence_sentence')}"
        )

        print(
            f"    Reason: {item.get('reason')}"
        )


# --------------------------------------------------
# MAIN EVALUATION
# --------------------------------------------------

def main():

    dataset = load_dataset()
    provider = OllamaProvider()

    language_results = defaultdict(list)
    failed_cases = []

    print("\nANDAAZ SE - AI ENGINE EVALUATION")
    print("=" * 65)

    print(f"Model: {provider.model}")
    print(f"Test cases: {len(dataset)}")

    for case in dataset:

        print("\n" + "=" * 65)

        print(
            f"Evaluating {case['id']} "
            f"({case['language']})"
        )

        try:

            result = evaluate_recipe(case, provider)

            language_results[
                case["language"]
            ].append(result)

            print("\nRECIPE NAME:")

            print(
                f"  Expected:  "
                f"{result['expected_recipe_name']}"
            )

            print(
                f"  Predicted: "
                f"{result['predicted_recipe_name']}"
            )

            print(
                f"  Result: "
                f"{'PASS' if result['recipe_name_correct'] else 'FAIL'}"
            )

            ingredients = result["ingredient_results"]

            # Ingredient name metrics.
            metrics = calculate_metrics(
                ingredients["true_positives"],
                ingredients["false_positives"],
                ingredients["false_negatives"],
            )

            print("\nINGREDIENT NAME METRICS:")

            print(
                f"  Precision: {metrics['precision'] * 100:.2f}%"
            )

            print(
                f"  Recall:    {metrics['recall'] * 100:.2f}%"
            )

            print(
                f"  F1 score:  {metrics['f1'] * 100:.2f}%"
            )

            # Individual field metrics.
            print("\nINGREDIENT FIELD ACCURACY:")

            print_field_metrics(
                ingredients["field_results"]
            )

            # Complete ingredient records.
            print("\nEND-TO-END INGREDIENT RECORD METRICS:")

            record_metrics = calculate_metrics(
                ingredients["record_metrics"]["true_positives"],
                ingredients["record_metrics"]["false_positives"],
                ingredients["record_metrics"]["false_negatives"],
            )

            print(
                f"  Precision: "
                f"{record_metrics['precision'] * 100:.2f}%"
            )

            print(
                f"  Recall: "
                f"{record_metrics['recall'] * 100:.2f}%"
            )

            print(
                f"  F1 score: "
                f"{record_metrics['f1'] * 100:.2f}%"
            )

            print_ingredient_diagnostics(ingredients)

            # Cooking steps.
            steps = result["step_results"]

            print("\nCOOKING STEP METRICS:")

            print(
                f"  Exact instruction matches: "
                f"{steps['exact_matches']}/"
                f"{steps['expected_count']}"
            )

            print(
                f"  Predicted step count: "
                f"{steps['predicted_count']}"
            )

            print(
                f"  Exact sequence match: "
                f"{'PASS' if steps['order_correct'] else 'FAIL'}"
            )

            print_step_diagnostics(steps)

            # Evidence validation.
            print("\nINGREDIENT EVIDENCE SUMMARY:")

            ingredient_counts, quantity_counts = (
                count_ingredient_evidence(
                    result["ingredient_evidence"]
                )
            )

            print(
                "  Ingredient names:",
                dict(ingredient_counts)
            )

            print(
                "  Quantities:",
                dict(quantity_counts)
            )

            print_evidence_details(result)

        except Exception as error:

            failed_cases.append(case["id"])

            print(
                f"\nERROR: {type(error).__name__}: {error}"
            )

    # --------------------------------------------------
    # LANGUAGE-WISE SUMMARY
    # --------------------------------------------------

    print("\n\nLANGUAGE-WISE EVALUATION SUMMARY")
    print("=" * 65)

    for language, results in sorted(
        language_results.items()
    ):

        print(f"\nLanguage: {language}")

        print(f"Successful cases: {len(results)}")

        totals = {
            "tp": 0,
            "fp": 0,
            "fn": 0,
        }

        record_totals = {
            "tp": 0,
            "fp": 0,
            "fn": 0,
        }

        field_totals = {
            field: {
                "correct": 0,
                "total": 0,
            }
            for field in (
                "quantity",
                "unit",
                "is_approximate",
            )
        }

        step_correct = 0
        step_total = 0

        sequence_correct = 0
        recipe_names_correct = 0

        for result in results:

            ingredients = result["ingredient_results"]

            totals["tp"] += ingredients["true_positives"]
            totals["fp"] += ingredients["false_positives"]
            totals["fn"] += ingredients["false_negatives"]

            record_totals["tp"] += (
                ingredients["record_metrics"]["true_positives"]
            )

            record_totals["fp"] += (
                ingredients["record_metrics"]["false_positives"]
            )

            record_totals["fn"] += (
                ingredients["record_metrics"]["false_negatives"]
            )

            for field, values in (
                ingredients["field_results"].items()
            ):

                field_totals[field]["correct"] += (
                    values["correct"]
                )

                field_totals[field]["total"] += (
                    values["total"]
                )

            steps = result["step_results"]

            step_correct += steps["exact_matches"]
            step_total += steps["expected_count"]

            sequence_correct += int(
                steps["order_correct"]
            )

            recipe_names_correct += int(
                result["recipe_name_correct"]
            )

        metrics = calculate_metrics(
            totals["tp"],
            totals["fp"],
            totals["fn"],
        )

        print("\nINGREDIENT NAME METRICS:")

        print(
            f"  Precision: {metrics['precision'] * 100:.2f}%"
        )

        print(
            f"  Recall:    {metrics['recall'] * 100:.2f}%"
        )

        print(
            f"  F1:        {metrics['f1'] * 100:.2f}%"
        )

        print("\nINGREDIENT FIELD ACCURACY:")

        print_field_metrics(field_totals)

        record_metrics = calculate_metrics(
            record_totals["tp"],
            record_totals["fp"],
            record_totals["fn"],
        )

        print("\nEND-TO-END INGREDIENT RECORD METRICS:")

        print(
            f"  Precision: "
            f"{record_metrics['precision'] * 100:.2f}%"
        )

        print(
            f"  Recall: "
            f"{record_metrics['recall'] * 100:.2f}%"
        )

        print(
            f"  F1: "
            f"{record_metrics['f1'] * 100:.2f}%"
        )

        print(
            f"\nCooking step exact match: "
            f"{percentage(step_correct, step_total):.2f}%"
        )

        print(
            f"Cooking sequence accuracy: "
            f"{percentage(sequence_correct, len(results)):.2f}%"
        )

        print(
            f"Recipe name accuracy: "
            f"{percentage(recipe_names_correct, len(results)):.2f}%"
        )

    # --------------------------------------------------
    # FINAL SUMMARY
    # --------------------------------------------------

    print("\n" + "=" * 65)

    print(
        f"Successful cases: "
        f"{sum(map(len, language_results.values()))}"
    )

    print(f"Failed cases: {len(failed_cases)}")

    if failed_cases:

        print(
            "Failed case IDs:",
            ", ".join(failed_cases)
        )

    print("\nEvaluation completed.")

    print(
        "Note: Results are based on a small initial dataset. "
        "They are not representative of real-world accuracy."
    )


if __name__ == "__main__":
    main()
