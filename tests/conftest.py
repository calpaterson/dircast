from dircast.files import FileMetadata


def pytest_assertrepr_compare(op, left, right):
    if (
        isinstance(left, FileMetadata)
        and isinstance(right, FileMetadata)
        and op == "=="
    ):
        return [
            "Comparing FileMetadata instances:",
            f"   vals: {vars(left)} != {vars(right)}",
        ]
