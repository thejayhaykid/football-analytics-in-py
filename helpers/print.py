def divide(title=None):
    line_length = 67
    print("\n" + "-" * line_length + "\n")
    if title:
        padding = (line_length - len(title) - 2) // 2
        extra_dash = "-" if (line_length - len(title) - 2) % 2 != 0 else ""
        print(f"{'-' * padding} {title} {'-' * padding}{extra_dash}")
        print("\n" + "-" * line_length + "\n")
