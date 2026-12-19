from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from .models import StaffProfile
from .forms import StaffForm


@login_required
def staff_list(request):
    staff = StaffProfile.objects.select_related('user').all()

    role_filter = request.GET.get('role')
    if role_filter:
        staff = staff.filter(role=role_filter)

    search = request.GET.get('search', '')
    if search:
        staff = staff.filter(
            user__first_name__icontains=search
        ) | staff.filter(
            user__last_name__icontains=search
        ) | staff.filter(
            user__username__icontains=search
        )

    context = {
        'staff_list': staff,
        'roles': StaffProfile.ROLE_CHOICES,
        'selected_role': role_filter,
        'search': search,
    }
    return render(request, 'staff/staff_list.html', context)


@login_required
def staff_create(request):
    if request.method == 'POST':
        form = StaffForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data.get('password', 'changeme123')
            if not password:
                password = 'changeme123'

            if User.objects.filter(username=username).exists():
                messages.error(request, 'Username already exists!')
                return render(request, 'staff/staff_form.html', {'form': form, 'title': 'Add Staff Member'})

            user = User.objects.create_user(
                username=username,
                password=password,
                first_name=form.cleaned_data.get('first_name', ''),
                last_name=form.cleaned_data.get('last_name', ''),
                email=form.cleaned_data.get('email', ''),
            )
            profile = form.save(commit=False)
            profile.user = user
            profile.save()
            messages.success(request, f'Staff member {user.get_full_name()} created successfully!')
            return redirect('staff_list')
    else:
        form = StaffForm()
    return render(request, 'staff/staff_form.html', {'form': form, 'title': 'Add Staff Member'})


@login_required
def staff_edit(request, pk):
    profile = get_object_or_404(StaffProfile, pk=pk)
    if request.method == 'POST':
        form = StaffForm(request.POST, instance=profile)
        if form.is_valid():
            user = profile.user
            user.first_name = form.cleaned_data.get('first_name', '')
            user.last_name = form.cleaned_data.get('last_name', '')
            user.email = form.cleaned_data.get('email', '')
            password = form.cleaned_data.get('password')
            if password:
                user.set_password(password)
            user.save()
            form.save()
            messages.success(request, f'Staff member {user.get_full_name()} updated successfully!')
            return redirect('staff_list')
    else:
        form = StaffForm(instance=profile)
    return render(request, 'staff/staff_form.html', {'form': form, 'title': 'Edit Staff Member', 'profile': profile})


@login_required
def staff_delete(request, pk):
    profile = get_object_or_404(StaffProfile, pk=pk)
    if request.method == 'POST':
        user = profile.user
        profile.delete()
        user.delete()
        messages.success(request, 'Staff member removed successfully!')
    return redirect('staff_list')
