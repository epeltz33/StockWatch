"""Where the public source code lives, for links from the site to it."""

REPO_URL = "https://github.com/epeltz33/StockWatch"


def source_url(path):
    """The file on main. No line numbers: those drift, file names rarely do."""
    return f"{REPO_URL}/blob/main/{path}"
