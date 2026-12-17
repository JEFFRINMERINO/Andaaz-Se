class MockLLMProvider:

    def __init__(self, mock_response=None):
        self.mock_response = mock_response

    def generate(self, transcript: str) -> dict:

        if not transcript or not transcript.strip():
            raise ValueError("Transcript cannot be empty.")

        if self.mock_response is not None:
            return self.mock_response

        return {
            "recipe_name": "Tomato Rice",
            "ingredients": [
                {
                    "name": "rice",
                    "quantity": "2",
                    "unit": "cups",
                    "is_approximate": False
                },
                {
                    "name": "tomato",
                    "quantity": "2",
                    "unit": None,
                    "is_approximate": False
                },
                {
                    "name": "salt",
                    "quantity": None,
                    "unit": None,
                    "is_approximate": False
                }
            ],
            "steps": [
                {
                    "step_number": 1,
                    "instruction": "Wash the rice."
                },
                {
                    "step_number": 2,
                    "instruction": "Chop the tomatoes."
                },
                {
                    "step_number": 3,
                    "instruction": "Cook the rice with tomatoes and salt."
                }
            ]
        }