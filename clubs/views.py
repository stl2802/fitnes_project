from django.core.paginator import EmptyPage, PageNotAnInteger, Paginator
from django.shortcuts import get_object_or_404, render

from .models import Club

# Create your views here.


def clubs_list(request):

    clubs_list = Club.objects.all()
    paginator = Paginator(clubs_list, 3)
    page_number = request.GET.get('page')

    try:
        clubs = paginator.page(page_number)
    except PageNotAnInteger:
        clubs = paginator.page(1)
    except EmptyPage:
        clubs = paginator.page(paginator.num_pages)
    return render(request, 'clubs/club/list.html', {'clubs': clubs})


def club_detail(request, pk):
    club = get_object_or_404(Club, pk=pk)
    return render(request, 'clubs/club/detail.html', {'club': club})
