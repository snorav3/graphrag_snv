from gr_commons.constants import DELIMITER
from gr_commons.utility.utils import count_tokens


def table(
    name: str, header: list[str], rows: list[list[str]], max_tokens: int
) -> tuple[str, list[list[str]]]:
    text = f"-----{name}-----\n" + DELIMITER.join(header) + "\n"
    used = count_tokens(text)
    kept: list[list[str]] = []

    for raw in rows:
        row = [str(r) for r in raw]
        line = DELIMITER.join(row) + "\n"
        cost = count_tokens(line)
        if used + cost > max_tokens:
            break
        text += line
        used += cost
        kept.append(row)

    return text, kept
