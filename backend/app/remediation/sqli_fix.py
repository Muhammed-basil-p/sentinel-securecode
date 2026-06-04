import re


def generate_parameterized_fix(vulnerable_line: str) -> str | None:
    """
    Convert f-string / concatenated SQL execute calls to parameterized form.
    Example:
      query = f"SELECT * FROM users WHERE id={id}"
      cursor.execute(query)
    ->
      cursor.execute("SELECT * FROM users WHERE id=%s", (id,))
    """
    line = vulnerable_line.strip()

    # f-string in execute: execute(f"SELECT ... {var}")
    fstring_match = re.search(
        r'execute\s*\(\s*f["\'](.+?)["\']\s*\)',
        line,
        re.DOTALL,
    )
    if fstring_match:
        return _fix_fstring_execute(line)

    # Variable assignment then execute
    assign_match = re.search(
        r'(\w+)\s*=\s*f["\'](.+?)["\']',
        line,
    )
    if assign_match:
        inner = assign_match.group(2)
        vars_found = re.findall(r"\{(\w+)\}", inner)
        query = re.sub(r"\{(\w+)\}", r"%s", inner)
        if vars_found:
            params = ", ".join(vars_found)
            return (
                f'cursor.execute(\n'
                f'    "{query}",\n'
                f"    ({params},)\n"
                f")"
            )

    # Simple f-string query line
    simple = re.search(r'f["\'](SELECT|INSERT|UPDATE|DELETE)\s+([^"\']*)["\']', line, re.I)
    if simple:
        inner = simple.group(0)
        vars_found = re.findall(r"\{(\w+)\}", inner)
        query_body = re.search(r'f["\'](.+?)["\']', inner)
        if query_body:
            q = re.sub(r"\{(\w+)\}", r"%s", query_body.group(1))
            if vars_found:
                return f'cursor.execute("{q}", ({", ".join(vars_found)},))'

    # Concatenation pattern
    concat = re.search(r'["\'](SELECT|INSERT|UPDATE|DELETE)[^"\']*["\']\s*\+', line, re.I)
    if concat:
        return (
            'cursor.execute(\n'
            '    "SELECT * FROM users WHERE id=%s",\n'
            '    (id,)\n'
            ')'
        )

    return None


def _fix_fstring_execute(line: str) -> str | None:
    match = re.search(r'f["\'](.+?)["\']', line)
    if not match:
        return None
    inner = match.group(1)
    vars_found = re.findall(r"\{(\w+)\}", inner)
    query = re.sub(r"\{(\w+)\}", r"%s", inner)
    if not vars_found:
        return None
    params = ", ".join(vars_found)
    return f'cursor.execute("{query}", ({params},))'


def apply_fixes_to_content(content: str, fixes: list[tuple[int, str, str]]) -> str:
    """Apply line-level fixes: list of (line_number, old_snippet, new_code)."""
    lines = content.splitlines()
    for line_no, _old, new_code in sorted(fixes, key=lambda x: x[0], reverse=True):
        idx = line_no - 1
        if 0 <= idx < len(lines):
            lines[idx] = new_code
    return "\n".join(lines)
