# from django.shortcuts import render, get_object_or_404, redirect
# from .models import Membership
# from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
# from django.contrib import messages
# # Create your views here.
# def memberships_index(request):
#     memberships_list = Membership.objects.all()
#     paginator = Paginator(memberships_list, 3)
#     page_number = request.GET.get('page')

#     try:
#         memberships = paginator.page(page_number)
#     except PageNotAnInteger:
#         memberships = paginator.page(1)
#     except EmptyPage:
#         memberships = paginator.page(paginator.num_pages)
#     return render(request, 'memberships/membership/index.html', {'memberships': memberships})

# def membership_detail(request, pk):
#     membership = get_object_or_404(Membership, pk=pk)
#     return render(request, 'memberships/membership/detail.html', {'membership': membership})

# def membership_option(request, pk):
#     if request.method == 'POST':
#         form = RepairMemberCardForm(request.POST)
#         if form.is_valid():
#             membership = form.save()
#             messages.success(request, f'карта успешно создана для {membership.user.email}!')
#             return redirect('profile')
#     else:
#         form = RepairMemberCardForm()
#     return render(request, 'users/register.html', {'form': form})