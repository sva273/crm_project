from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Sum, Q
from django.utils import timezone
from django.core.exceptions import PermissionDenied
from datetime import timedelta
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
import json

from .models import Client, Deal, Task, Activity
from .forms import ClientForm, DealForm, TaskForm, ActivityForm, ClientFilterForm
from .permissions import require_role, can_view_object, can_edit_object
from .utils import get_filtered_queryset, create_activity, get_object_activities
from .paginations import paginate_queryset


@login_required
def dashboard(request):
    """Dashboard with metrics and charts"""
    # Get filtered querysets based on role
    clients = get_filtered_queryset(request.user, Client)
    deals = get_filtered_queryset(request.user, Deal)
    tasks = get_filtered_queryset(request.user, Task)
    
    # Optimize: Get all metrics in single queries using aggregation
    today = timezone.now().date()
    
    # Metrics - use single aggregation query
    clients_metrics = clients.aggregate(
        total=Count('id'),
        new=Count('id', filter=Q(status='new'))
    )
    
    deals_metrics = deals.aggregate(
        total=Count('id')
    )
    
    tasks_metrics = tasks.filter(completed=False).aggregate(
        total=Count('id')
    )
    
    # Deals by stage - optimized
    deals_by_stage = deals.values('stage').annotate(count=Count('id')).order_by('stage')
    stage_choices = dict(Deal._meta.get_field('stage').choices)
    deals_stage_data = {}
    for stage_key, stage_name in stage_choices.items():
        count = next((item['count'] for item in deals_by_stage if item['stage'] == stage_key), 0)
        deals_stage_data[stage_key] = {
            'name': stage_name,
            'count': count
        }
    
    # Upcoming tasks (next 7 days) - prefetch related for client/deal
    upcoming_tasks = tasks.filter(
        completed=False,
        due_date__lte=today + timedelta(days=7)
    ).select_related('client', 'deal', 'assigned_to').order_by('due_date')[:10]
    
    # Add flags for tasks
    for task in upcoming_tasks:
        task.is_urgent = task.due_date < today
        task.is_warning = task.due_date <= today + timedelta(days=3)
    
    # Sales chart (last 6 months)
    six_months_ago = timezone.now() - timedelta(days=180)
    sales_data = deals.filter(
        close_date__gte=six_months_ago,
        close_date__isnull=False
    ).extra(
        select={'month': "strftime('%%Y-%%m', close_date)"}
    ).values('month').annotate(
        total=Sum('amount')
    ).order_by('month')
    
    context = {
        'new_clients_count': clients_metrics['new'],
        'deals_stage_data': deals_stage_data,
        'upcoming_tasks': upcoming_tasks,
        'sales_data': list(sales_data),
        'total_deals': deals_metrics['total'],
        'total_clients': clients_metrics['total'],
        'total_tasks': tasks_metrics['total'],
        'today': today,
    }
    
    return render(request, 'crm/dashboard.html', context)


@login_required
@require_role('admin', 'manager', 'viewer')
def clients_list(request):
    """Client list with filters"""
    form = ClientFilterForm(request.GET)
    clients = get_filtered_queryset(request.user, Client)
    
    # Optimize: Use select_related for manager to avoid N+1 queries
    clients = clients.select_related('manager')
    
    # Apply filters
    if form.is_valid():
        if form.cleaned_data.get('manager'):
            clients = clients.filter(manager=form.cleaned_data['manager'])
        if form.cleaned_data.get('status'):
            clients = clients.filter(status=form.cleaned_data['status'])
        if form.cleaned_data.get('source'):
            clients = clients.filter(source=form.cleaned_data['source'])
        if form.cleaned_data.get('search'):
            search_term = form.cleaned_data['search']
            clients = clients.filter(
                Q(name__icontains=search_term) |
                Q(company__icontains=search_term) |
                Q(email__icontains=search_term) |
                Q(phone__icontains=search_term)
            )
    
    # Pagination
    clients = paginate_queryset(clients, request.GET.get('page', 1), per_page=25)
    
    context = {
        'clients': clients,
        'form': form,
    }
    return render(request, 'crm/clients_list.html', context)


@login_required
@require_role('admin', 'manager', 'viewer')
def client_detail(request, pk):
    """Client detail information"""
    client = get_object_or_404(Client.objects.select_related('manager').filter(pk=pk))
    
    if not can_view_object(request.user, client):
        raise PermissionDenied
    
    if request.method == 'POST':
        form = ActivityForm(request.POST)
        if form.is_valid():
            activity = form.save(commit=False)
            activity.user = request.user
            activity.client = client
            activity.save()
            return redirect('crm:client_detail', pk=client.pk)
    else:
        form = ActivityForm(initial={'client': client})
    
    return render(request, 'crm/client_detail.html', {
        'client': client,
        'deals': client.deals.select_related('client', 'manager').all(),
        'tasks': client.tasks.select_related('assigned_to', 'client', 'deal').all(),
        'activities': get_object_activities(client, 20),
        'activity_form': form,
    })


@login_required
@require_role('admin', 'manager')
def client_create(request):
    """Create new client"""
    form = ClientForm(request.POST or None)
    if form.is_valid():
        client = form.save()
        create_activity(request.user, 'other', f'New client created: {client.name}', client=client)
        return redirect('crm:client_detail', pk=client.pk)
    return render(request, 'crm/client_form.html', {'form': form, 'title': 'Create Client'})


@login_required
@require_role('admin', 'manager')
def client_edit(request, pk):
    """Edit client"""
    client = get_object_or_404(Client, pk=pk)
    if not can_edit_object(request.user, client):
        raise PermissionDenied
    
    form = ClientForm(request.POST or None, instance=client)
    if form.is_valid():
        old_status = client.status
        client = form.save()
        if old_status != client.status:
            old_display = dict(Client._meta.get_field("status").choices).get(old_status, old_status)
            create_activity(request.user, 'status_change', 
                          f'Status changed from "{old_display}" to "{client.get_status_display()}"',
                          client=client)
        return redirect('crm:client_detail', pk=client.pk)
    return render(request, 'crm/client_form.html', {'form': form, 'client': client, 'title': 'Edit Client'})


@login_required
@require_role('admin', 'manager', 'viewer')
def deals_kanban(request):
    """Deals kanban board"""
    deals = get_filtered_queryset(request.user, Deal)
    
    # Optimize: Use select_related to avoid N+1 queries
    deals = deals.select_related('client', 'manager')
    
    # Filter by stage (if passed in GET)
    stage_filter = request.GET.get('stage')
    if stage_filter:
        deals = deals.filter(stage=stage_filter)
    
    # Optimize: Group deals by stage in Python instead of multiple DB queries
    stages = dict(Deal._meta.get_field('stage').choices)
    deals_list = list(deals)  # Fetch all deals once
    deals_by_stage = {}
    for stage_key, stage_name in stages.items():
        stage_deals = [d for d in deals_list if d.stage == stage_key]
        deals_by_stage[stage_key] = {
            'name': stage_name,
            'deals': stage_deals
        }
    
    context = {
        'deals_by_stage': deals_by_stage,
        'stage_filter': stage_filter,
    }
    return render(request, 'crm/deals_kanban.html', context)


@login_required
@require_role('admin', 'manager')
@require_http_methods(["POST"])
def deal_update_stage(request, pk):
    """Update deal stage (for drag-and-drop)"""
    deal = get_object_or_404(Deal, pk=pk)
    if not can_edit_object(request.user, deal):
        return JsonResponse({'success': False, 'error': 'No permission'}, status=403)
    
    new_stage = request.POST.get('stage')
    stage_choices = dict(Deal._meta.get_field('stage').choices)
    if new_stage not in stage_choices:
        return JsonResponse({'success': False}, status=400)
    
    old_stage = deal.stage
    deal.stage = new_stage
    deal.save()
    create_activity(request.user, 'status_change',
                   f'Stage changed from "{stage_choices.get(old_stage, old_stage)}" to "{deal.get_stage_display()}"',
                   deal=deal)
    return JsonResponse({'success': True})


@login_required
@require_role('admin', 'manager', 'viewer')
def deal_detail(request, pk):
    """Deal detail information"""
    deal = get_object_or_404(Deal.objects.select_related('client', 'manager').filter(pk=pk))
    if not can_view_object(request.user, deal):
        raise PermissionDenied
    
    return render(request, 'crm/deal_detail.html', {
        'deal': deal,
        'tasks': deal.tasks.select_related('assigned_to', 'client', 'deal').all(),
        'activities': get_object_activities(deal, 20),
    })


@login_required
@require_role('admin', 'manager')
def deal_create(request):
    """Create new deal"""
    form = DealForm(request.POST or None)
    if form.is_valid():
        deal = form.save()
        create_activity(request.user, 'other', f'New deal created: {deal.title}', deal=deal)
        return redirect('crm:deal_detail', pk=deal.pk)
    return render(request, 'crm/deal_form.html', {'form': form, 'title': 'Create Deal'})


@login_required
@require_role('admin', 'manager', 'viewer')
def tasks_calendar(request):
    """Tasks calendar"""
    tasks = get_filtered_queryset(request.user, Task).filter(completed=False).select_related('assigned_to', 'client', 'deal')
    tasks_data = [{'id': t.id, 'title': t.title, 'start': t.due_date.isoformat(), 'url': f'/tasks/{t.id}/'} for t in tasks]
    return render(request, 'crm/tasks.html', {'tasks': tasks, 'tasks_data_json': json.dumps(tasks_data)})


@login_required
@require_role('admin', 'manager', 'viewer')
def task_detail(request, pk):
    """Task detail information"""
    task = get_object_or_404(Task.objects.select_related('assigned_to', 'client', 'deal').filter(pk=pk))
    if not can_view_object(request.user, task):
        raise PermissionDenied
    
    if request.method == 'POST' and can_edit_object(request.user, task):
        completed = request.POST.get('completed') == 'on'
        if task.completed != completed:
            task.completed = completed
            task.save()
            create_activity(request.user, 'status_change',
                          f'Task {"completed" if completed else "reopened"}: {task.title}',
                          client=task.client, deal=task.deal)
        return redirect('crm:task_detail', pk=task.pk)
    
    today = timezone.now().date()
    task.is_urgent = task.due_date < today
    task.is_warning = task.due_date <= today + timedelta(days=3)
    
    obj = task.client or task.deal
    activities = obj.activities.select_related('user').filter(
        activity_type__in=['comment', 'call', 'email']
    )[:10] if obj else []
    
    return render(request, 'crm/task_detail.html', {'task': task, 'activities': activities})


@login_required
@require_role('admin', 'manager')
def task_create(request):
    """Create new task"""
    form = TaskForm(request.POST or None)
    if form.is_valid():
        task = form.save()
        create_activity(request.user, 'other', f'New task created: {task.title}',
                       client=task.client, deal=task.deal)
        return redirect('crm:tasks_calendar')
    return render(request, 'crm/task_form.html', {'form': form, 'title': 'Create Task'})
