
import io
import contextlib


def execute_code(code, input_data=None):

    try:
        code = code.replace("```python", "")
        code = code.replace("```", "").strip()

        output_buffer = io.StringIO()

        namespace = {}

        with contextlib.redirect_stdout(output_buffer):
            exec(code, namespace)

            if input_data is not None:

                if "solve" not in namespace:
                    raise ValueError(
                        "Generated code does not define solve(data)."
                    )

                result = namespace["solve"](input_data)

                if result is not None:
                    print(result)

        actual_output = output_buffer.getvalue().strip()

        return {
            "success": True,
            "output": actual_output
        }

    except Exception as e:

        return {
            "success": False,
            "output": str(e)
        }
