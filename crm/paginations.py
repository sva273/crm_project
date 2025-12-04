from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger


def paginate_queryset(queryset, page_number, per_page=25):
    """
    Paginate a queryset
    
    Args:
        queryset: QuerySet to paginate
        page_number: Current page number (from request.GET.get('page', 1))
        per_page: Number of items per page (default: 25)
    
    Returns:
        Page object with paginated results
    """
    paginator = Paginator(queryset, per_page)
    try:
        page = paginator.page(page_number)
    except PageNotAnInteger:
        page = paginator.page(1)
    except EmptyPage:
        page = paginator.page(paginator.num_pages)
    return page

