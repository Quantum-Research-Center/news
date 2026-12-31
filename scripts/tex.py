"""TeX that breaks a page: found in the articles and the AI claims before they are published."""
import re

# A control character is an escape such as \t in \theta or \f in \frac that a non-raw Python string swallowed; the
# others are macros the site's MathJax does not load. The research repository checks its papers the same way.
TEX_TRAPS = re.compile(r'[\x00-\x09\x0b-\x1f]|\\boldsymbol|\\lambdabar')


def tex_traps(value, where=''):
    """Each string inside a JSON value that contains a known TeX trap, as 'path: excerpt'."""
    if isinstance(value, str):
        m = TEX_TRAPS.search(value)
        return [f'{where}: {value[max(0, m.start()-30):m.end()+20]!r}'] if m else []
    items = value.items() if isinstance(value, dict) else enumerate(value) if isinstance(value, list) else ()
    return [hit for key, item in items for hit in tex_traps(item, f'{where}.{key}' if where else str(key))]
