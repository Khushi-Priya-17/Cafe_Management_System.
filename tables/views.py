from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from .models import Table
from .forms import TableForm


@login_required
def table_list(request):
    tables = Table.objects.all()
    available = tables.filter(status='available').count()
    occupied = tables.filter(status='occupied').count()
    reserved = tables.filter(status='reserved').count()
    context = {
        'tables': tables,
        'available': available,
        'occupied': occupied,
        'reserved': reserved,
    }
    return render(request, 'tables/table_list.html', context)


@login_required
def table_create(request):
    if request.method == 'POST':
        form = TableForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Table created successfully!')
            return redirect('table_list')
    else:
        form = TableForm()
    return render(request, 'tables/table_form.html', {'form': form, 'title': 'Add Table'})


@login_required
def table_edit(request, pk):
    table = get_object_or_404(Table, pk=pk)
    if request.method == 'POST':
        form = TableForm(request.POST, instance=table)
        if form.is_valid():
            form.save()
            messages.success(request, 'Table updated successfully!')
            return redirect('table_list')
    else:
        form = TableForm(instance=table)
    return render(request, 'tables/table_form.html', {'form': form, 'title': 'Edit Table', 'table': table})


@login_required
def table_delete(request, pk):
    table = get_object_or_404(Table, pk=pk)
    if request.method == 'POST':
        table.delete()
        messages.success(request, 'Table deleted successfully!')
    return redirect('table_list')


@login_required
def table_toggle_status(request, pk):
    table = get_object_or_404(Table, pk=pk)
    status_cycle = {'available': 'occupied', 'occupied': 'reserved', 'reserved': 'available'}
    table.status = status_cycle.get(table.status, 'available')
    table.save(update_fields=['status'])
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'status': table.status})
    messages.success(request, f'Table {table.number} is now {table.get_status_display()}.')
    return redirect('table_list')
