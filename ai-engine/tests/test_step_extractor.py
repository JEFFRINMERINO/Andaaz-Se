
from extraction.step_extractor import extract_steps


def test_extract_cooking_steps():
    transcript = (
        "Cook the dal until soft. "
        "Add tomatoes and salt. "
        "Boil for some time. "
        "Serve hot."
    )

    steps = extract_steps(transcript)

    assert len(steps) == 4
    assert steps[0].step_number == 1
    assert steps[0].instruction == "Cook the dal until soft."
    assert steps[3].instruction == "Serve hot."


def test_ignore_non_cooking_sentences():
    transcript = (
        "Sambar is a traditional dish. "
        "Cook the dal until soft."
    )

    steps = extract_steps(transcript)

    assert len(steps) == 1
    assert steps[0].instruction == "Cook the dal until soft."


def test_tamil_regression_extracts_washing_chopping_and_cooking_steps():
    transcript = (
        "முதலில் இரண்டு கப் அரிசியை நன்றாக கழுவவும். "
        "இரண்டு தக்காளியை நறுக்கவும். "
        "கொஞ்சம் உப்பு சேர்த்து அரிசி மென்மையாகும் வரை சமைக்கவும்."
    )
    steps = extract_steps(transcript, "ta-IN")
    assert [step.instruction for step in steps] == [
        "முதலில் இரண்டு கப் அரிசியை நன்றாக கழுவவும்.",
        "இரண்டு தக்காளியை நறுக்கவும்.",
        "கொஞ்சம் உப்பு சேர்த்து அரிசி மென்மையாகும் வரை சமைக்கவும்.",
    ]
