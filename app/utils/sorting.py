import re

def natural_sort_key(s):
    """
    Key function for natural sorting.
    Splits string into text and numeric chunks.
    Example: 'file10.txt' -> ['file', 10, '.txt']
    """
    if not s:
        return []
    return [int(text) if text.isdigit() else text.lower()
            for text in re.split('([0-9]+)', s)]
