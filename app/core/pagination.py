PAGE_WINDOW = 2


def page_numbers(page: int, total_pages: int) -> list[int]:
    """Page links around the current page; the template adds first, last and gaps."""
    total_pages = max(1, total_pages)
    page = min(max(1, page), total_pages)
    start = max(1, page - PAGE_WINDOW)
    end = min(total_pages, page + PAGE_WINDOW)
    return list(range(start, end + 1))
