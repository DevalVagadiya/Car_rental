import csv
from datetime import datetime
from functools import wraps
from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse, HttpResponseRedirect
from django.contrib import messages
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.db.models import Sum, Q, Count

from .models import (
    login_table, State, City, Area, Vehicle, Booking,
    Complaint, Feedback, Contactus, ChatMessage
)
from .admin_forms import (
    LoginTableAdminForm, StateAdminForm, CityAdminForm, AreaAdminForm,
    VehicleAdminForm, BookingAdminForm, ComplaintAdminForm,
    FeedbackAdminForm, ContactusAdminForm, ChatMessageAdminForm
)

def admin_required(view_func):
    """Decorator ensuring user is a Django superuser/staff or has an active admin session."""
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        is_admin = False
        if request.user.is_authenticated and (request.user.is_superuser or request.user.is_staff):
            is_admin = True
        elif request.session.get('is_superuser'):
            is_admin = True

        if not is_admin:
            messages.error(request, 'Administrator access required. Please log in with superuser credentials.')
            return redirect('/login')
        return view_func(request, *args, **kwargs)
    return _wrapped_view


# Model registry configuration
MODEL_REGISTRY = {
    'users': {
        'model': login_table,
        'form': LoginTableAdminForm,
        'name': 'User',
        'verbose_name_plural': 'Users (Login Table)',
        'slug': 'users',
        'icon': 'fa-users',
        'search_fields': ['name', 'email_id', 'phone_no', 'usertype'],
        'default_order': '-id',
        'select_related': [],
    },
    'vehicles': {
        'model': Vehicle,
        'form': VehicleAdminForm,
        'name': 'Vehicle',
        'verbose_name_plural': 'Vehicles',
        'slug': 'vehicles',
        'icon': 'fa-car',
        'search_fields': ['company', 'model_name', 'model_year', 'location'],
        'default_order': '-id',
        'select_related': ['vendor', 'state', 'city', 'area'],
    },
    'bookings': {
        'model': Booking,
        'form': BookingAdminForm,
        'name': 'Booking',
        'verbose_name_plural': 'Bookings',
        'slug': 'bookings',
        'icon': 'fa-calendar-check',
        'search_fields': ['user__name', 'user__email_id', 'vehicle__model_name', 'payment_status', 'cancellation_status'],
        'default_order': '-id',
        'select_related': ['user', 'vehicle'],
    },
    'states': {
        'model': State,
        'form': StateAdminForm,
        'name': 'State',
        'verbose_name_plural': 'States',
        'slug': 'states',
        'icon': 'fa-map-marked-alt',
        'search_fields': ['name'],
        'default_order': 'name',
        'select_related': [],
    },
    'cities': {
        'model': City,
        'form': CityAdminForm,
        'name': 'City',
        'verbose_name_plural': 'Cities',
        'slug': 'cities',
        'icon': 'fa-city',
        'search_fields': ['name', 'state__name'],
        'default_order': 'name',
        'select_related': ['state'],
    },
    'areas': {
        'model': Area,
        'form': AreaAdminForm,
        'name': 'Area',
        'verbose_name_plural': 'Areas',
        'slug': 'areas',
        'icon': 'fa-map-pin',
        'search_fields': ['name', 'city__name'],
        'default_order': 'name',
        'select_related': ['city'],
    },
    'complaints': {
        'model': Complaint,
        'form': ComplaintAdminForm,
        'name': 'Complaint',
        'verbose_name_plural': 'Complaints',
        'slug': 'complaints',
        'icon': 'fa-exclamation-triangle',
        'search_fields': ['user__name', 'vehicle__model_name', 'description'],
        'default_order': '-id',
        'select_related': ['user', 'vehicle'],
    },
    'feedbacks': {
        'model': Feedback,
        'form': FeedbackAdminForm,
        'name': 'Feedback',
        'verbose_name_plural': 'Feedbacks',
        'slug': 'feedbacks',
        'icon': 'fa-star',
        'search_fields': ['user__name', 'vehicle__model_name', 'comment'],
        'default_order': '-id',
        'select_related': ['user', 'vehicle'],
    },
    'contacts': {
        'model': Contactus,
        'form': ContactusAdminForm,
        'name': 'Contact Inquiry',
        'verbose_name_plural': 'Contact Messages',
        'slug': 'contacts',
        'icon': 'fa-envelope',
        'search_fields': ['name', 'email', 'subject', 'message'],
        'default_order': '-id',
        'select_related': [],
    },
    'chatmessages': {
        'model': ChatMessage,
        'form': ChatMessageAdminForm,
        'name': 'Chat Message',
        'verbose_name_plural': 'Chat Messages',
        'slug': 'chatmessages',
        'icon': 'fa-comments',
        'search_fields': ['user__name', 'message', 'response'],
        'default_order': '-created_at',
        'select_related': ['user'],
    },
}

def get_user_queryset():
    """Returns only real site users, excluding any admin / superuser accounts."""
    from django.contrib.auth.models import User
    admin_emails = list(User.objects.filter(Q(is_superuser=True) | Q(is_staff=True)).values_list('email', flat=True))
    admin_usernames = list(User.objects.filter(Q(is_superuser=True) | Q(is_staff=True)).values_list('username', flat=True))
    
    exclude_q = Q(comments__icontains='admin') | Q(phone_no='9999999999') | Q(email_id__iexact='vagadiyadeval165@gmail.com') | Q(name__iexact='rental')
    if admin_emails:
        exclude_q |= Q(email_id__in=[e for e in admin_emails if e])
    if admin_usernames:
        exclude_q |= Q(name__in=[u for u in admin_usernames if u])
        
    return login_table.objects.exclude(exclude_q)

def get_admin_common_context():
    """Returns counts and metadata for sidebar navigation."""
    counts = {
        'users': get_user_queryset().count(),
        'vehicles': Vehicle.objects.count(),
        'bookings': Booking.objects.count(),
        'states': State.objects.count(),
        'cities': City.objects.count(),
        'areas': Area.objects.count(),
        'complaints': Complaint.objects.count(),
        'feedbacks': Feedback.objects.count(),
        'contacts': Contactus.objects.count(),
        'chatmessages': ChatMessage.objects.count(),
    }
    return {
        'model_registry': MODEL_REGISTRY,
        'counts': counts,
    }


@admin_required
def admin_dashboard(request):
    """Main Admin Dashboard with metrics, quick actions, and recent activity."""
    common_ctx = get_admin_common_context()
    
    total_revenue = Booking.objects.filter(payment_status='Done').aggregate(total=Sum('booking_amount'))['total'] or 0
    confirmed_bookings = Booking.objects.filter(is_confirmed=True).count()
    pending_bookings = Booking.objects.filter(is_confirmed=False).count()
    user_qs = get_user_queryset()
    verified_users = user_qs.filter(is_verified=True).count()
    unverified_users = user_qs.filter(is_verified=False).count()
    lessors = user_qs.filter(usertype='Lessor').count()
    lessees = user_qs.filter(usertype='Lessee').count()

    recent_bookings = Booking.objects.select_related('user', 'vehicle').order_by('-id')[:6]
    recent_complaints = Complaint.objects.select_related('user', 'vehicle').order_by('-id')[:5]
    recent_contacts = Contactus.objects.order_by('-id')[:5]
    recent_vehicles = Vehicle.objects.select_related('vendor', 'city').order_by('-id')[:4]

    context = {
        **common_ctx,
        'active_tab': 'dashboard',
        'total_revenue': total_revenue,
        'confirmed_bookings': confirmed_bookings,
        'pending_bookings': pending_bookings,
        'verified_users': verified_users,
        'unverified_users': unverified_users,
        'lessors': lessors,
        'lessees': lessees,
        'recent_bookings': recent_bookings,
        'recent_complaints': recent_complaints,
        'recent_contacts': recent_contacts,
        'recent_vehicles': recent_vehicles,
    }
    return render(request, 'admin_panel/dashboard.html', context)


@admin_required
def admin_model_list(request, model_slug):
    """List view with search, filtering, and pagination for any model."""
    if model_slug not in MODEL_REGISTRY:
        messages.error(request, f'Model "{model_slug}" not recognized.')
        return redirect('admin_dashboard')

    config = MODEL_REGISTRY[model_slug]
    model_class = config['model']
    
    if model_slug == 'users':
        qs = get_user_queryset()
    else:
        qs = model_class.objects.all()
    if config['select_related']:
        qs = qs.select_related(*config['select_related'])
    qs = qs.order_by(config['default_order'])

    # Search functionality
    search_query = request.GET.get('q', '').strip()
    if search_query and config['search_fields']:
        q_obj = Q()
        for field in config['search_fields']:
            q_obj |= Q(**{f"{field}__icontains": search_query})
        qs = qs.filter(q_obj)

    # Optional filters
    usertype_filter = request.GET.get('usertype')
    if usertype_filter and model_slug == 'users':
        qs = qs.filter(usertype=usertype_filter)

    is_verified_filter = request.GET.get('is_verified')
    if is_verified_filter is not None and is_verified_filter != '' and model_slug == 'users':
        qs = qs.filter(is_verified=(is_verified_filter.lower() in ['1', 'true']))

    payment_status_filter = request.GET.get('payment_status')
    if payment_status_filter and model_slug == 'bookings':
        qs = qs.filter(payment_status=payment_status_filter)

    is_confirmed_filter = request.GET.get('is_confirmed')
    if is_confirmed_filter is not None and is_confirmed_filter != '' and model_slug == 'bookings':
        qs = qs.filter(is_confirmed=(is_confirmed_filter.lower() in ['1', 'true']))

    # Pagination
    paginator = Paginator(qs, 15)
    page_number = request.GET.get('page')
    try:
        page_obj = paginator.page(page_number)
    except PageNotAnInteger:
        page_obj = paginator.page(1)
    except EmptyPage:
        page_obj = paginator.page(paginator.num_pages)

    common_ctx = get_admin_common_context()
    context = {
        **common_ctx,
        'active_tab': model_slug,
        'config': config,
        'page_obj': page_obj,
        'total_count': qs.count(),
        'search_query': search_query,
        'usertype_filter': usertype_filter,
        'is_verified_filter': is_verified_filter,
        'payment_status_filter': payment_status_filter,
        'is_confirmed_filter': is_confirmed_filter,
    }
    return render(request, 'admin_panel/model_list.html', context)


@admin_required
def admin_model_add(request, model_slug):
    """Add a new instance of any model."""
    if model_slug not in MODEL_REGISTRY:
        messages.error(request, f'Model "{model_slug}" not recognized.')
        return redirect('admin_dashboard')

    config = MODEL_REGISTRY[model_slug]
    form_class = config['form']

    if request.method == 'POST':
        form = form_class(request.POST, request.FILES)
        if form.is_valid():
            instance = form.save()
            messages.success(request, f'Successfully created new {config["name"]} (ID: #{instance.id})!')
            return redirect('admin_model_list', model_slug=model_slug)
        else:
            messages.error(request, 'Please correct the errors indicated below.')
    else:
        form = form_class()

    common_ctx = get_admin_common_context()
    context = {
        **common_ctx,
        'active_tab': model_slug,
        'config': config,
        'form': form,
        'action': 'Add',
    }
    return render(request, 'admin_panel/model_form.html', context)


@admin_required
def admin_model_edit(request, model_slug, pk):
    """Edit an existing instance of any model."""
    if model_slug not in MODEL_REGISTRY:
        messages.error(request, f'Model "{model_slug}" not recognized.')
        return redirect('admin_dashboard')

    config = MODEL_REGISTRY[model_slug]
    model_class = config['model']
    instance = get_object_or_404(model_class, pk=pk)
    form_class = config['form']

    if request.method == 'POST':
        form = form_class(request.POST, request.FILES, instance=instance)
        if form.is_valid():
            form.save()
            messages.success(request, f'Successfully updated {config["name"]} (ID: #{instance.id})!')
            return redirect('admin_model_list', model_slug=model_slug)
        else:
            messages.error(request, 'Please correct the errors indicated below.')
    else:
        form = form_class(instance=instance)

    common_ctx = get_admin_common_context()
    context = {
        **common_ctx,
        'active_tab': model_slug,
        'config': config,
        'form': form,
        'instance': instance,
        'action': 'Edit',
    }
    return render(request, 'admin_panel/model_form.html', context)


@admin_required
def admin_model_delete(request, model_slug, pk):
    """Delete an instance of any model with confirmation."""
    if model_slug not in MODEL_REGISTRY:
        messages.error(request, f'Model "{model_slug}" not recognized.')
        return redirect('admin_dashboard')

    config = MODEL_REGISTRY[model_slug]
    model_class = config['model']
    instance = get_object_or_404(model_class, pk=pk)

    if request.method == 'POST':
        item_repr = str(instance)
        instance.delete()
        messages.success(request, f'Successfully deleted {config["name"]} "{item_repr}" (ID: #{pk}).')
        return redirect('admin_model_list', model_slug=model_slug)

    common_ctx = get_admin_common_context()
    context = {
        **common_ctx,
        'active_tab': model_slug,
        'config': config,
        'instance': instance,
    }
    return render(request, 'admin_panel/model_confirm_delete.html', context)


@admin_required
def admin_toggle_user_verify(request, pk):
    """Quick toggle for user verification status."""
    user = get_object_or_404(login_table, pk=pk)
    user.is_verified = not user.is_verified
    user.save(update_fields=['is_verified'])
    status_str = "Verified" if user.is_verified else "Unverified"
    messages.success(request, f'User "{user.name}" status updated to {status_str}.')
    return HttpResponseRedirect(request.META.get('HTTP_REFERER') or redirect('admin_model_list', model_slug='users'))


@admin_required
def admin_toggle_booking_confirm(request, pk):
    """Quick toggle for booking confirmation status."""
    booking = get_object_or_404(Booking, pk=pk)
    booking.is_confirmed = not booking.is_confirmed
    booking.save(update_fields=['is_confirmed'])
    status_str = "Confirmed" if booking.is_confirmed else "Pending"
    messages.success(request, f'Booking #{booking.id} status updated to {status_str}.')
    return HttpResponseRedirect(request.META.get('HTTP_REFERER') or redirect('admin_model_list', model_slug='bookings'))


@admin_required
def admin_update_booking_status(request, pk):
    """Quick update for booking payment status or cancellation status."""
    booking = get_object_or_404(Booking, pk=pk)
    if request.method == 'POST':
        payment_status = request.POST.get('payment_status')
        cancellation_status = request.POST.get('cancellation_status')
        if payment_status:
            booking.payment_status = payment_status
        if cancellation_status:
            booking.cancellation_status = cancellation_status
        booking.save()
        messages.success(request, f'Booking #{booking.id} details updated.')
    return HttpResponseRedirect(request.META.get('HTTP_REFERER') or redirect('admin_model_list', model_slug='bookings'))


def _get_filtered_bookings_report(request):
    """Filter bookings by daily, monthly, or date-range criteria and approval status."""
    bookings = Booking.objects.select_related('user', 'vehicle').order_by('-booking_date', '-id')
    filter_type = request.GET.get('filter_type', 'all')
    daily_date = request.GET.get('daily_date', '').strip()
    month_val = request.GET.get('month', '').strip()
    start_date = request.GET.get('start_date', '').strip()
    end_date = request.GET.get('end_date', '').strip()
    approval_status = request.GET.get('approval_status', 'all')

    if filter_type == 'daily' and daily_date:
        try:
            parsed_date = datetime.strptime(daily_date, '%Y-%m-%d').date()
            bookings = bookings.filter(booking_date__date=parsed_date)
        except ValueError:
            pass
    elif filter_type == 'monthly' and month_val:
        try:
            year_str, month_str = month_val.split('-')
            bookings = bookings.filter(booking_date__year=int(year_str), booking_date__month=int(month_str))
        except (ValueError, TypeError):
            pass
    elif filter_type == 'date_range':
        if start_date:
            try:
                parsed_start = datetime.strptime(start_date, '%Y-%m-%d').date()
                bookings = bookings.filter(booking_date__date__gte=parsed_start)
            except ValueError:
                pass
        if end_date:
            try:
                parsed_end = datetime.strptime(end_date, '%Y-%m-%d').date()
                bookings = bookings.filter(booking_date__date__lte=parsed_end)
            except ValueError:
                pass

    if approval_status == 'confirmed':
        bookings = bookings.filter(is_confirmed=True)
    elif approval_status == 'pending':
        bookings = bookings.filter(is_confirmed=False)

    return bookings, {
        'filter_type': filter_type,
        'daily_date': daily_date,
        'month_val': month_val,
        'start_date': start_date,
        'end_date': end_date,
        'approval_status': approval_status,
    }


@admin_required
def admin_booking_reports(request):
    """Display booking reports with Daily, Monthly, and Date-Wise filters."""
    bookings, filter_ctx = _get_filtered_bookings_report(request)
    total_bookings = bookings.count()
    total_revenue = bookings.filter(payment_status='Done').aggregate(total=Sum('booking_amount'))['total'] or 0
    confirmed_count = bookings.filter(is_confirmed=True).count()
    pending_count = bookings.filter(is_confirmed=False).count()

    common_ctx = get_admin_common_context()
    context = {
        **common_ctx,
        **filter_ctx,
        'active_tab': 'reports',
        'bookings': bookings,
        'total_bookings': total_bookings,
        'total_revenue': total_revenue,
        'confirmed_count': confirmed_count,
        'pending_count': pending_count,
    }
    return render(request, 'admin_panel/reports.html', context)


@admin_required
def admin_booking_reports_download(request):
    """Download filtered booking report as a CSV file."""
    bookings, filter_ctx = _get_filtered_bookings_report(request)
    filename = f"booking_report_{filter_ctx['filter_type']}.csv"

    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="{filename}"'

    writer = csv.writer(response)
    writer.writerow([
        'Booking ID', 'Customer Name', 'Customer Email', 'Customer Phone',
        'Vehicle', 'Company', 'Booking Date', 'Booking From', 'Booking To',
        'Amount', 'Payment Mode', 'Payment Status', 'Approval Status', 'Cancellation Status'
    ])

    for b in bookings:
        writer.writerow([
            b.id,
            b.user.name,
            b.user.email_id,
            b.user.phone_no,
            b.vehicle.model_name,
            b.vehicle.company,
            b.booking_date.strftime('%Y-%m-%d %H:%M') if b.booking_date else '',
            b.booking_from.strftime('%Y-%m-%d %H:%M') if b.booking_from else '',
            b.booking_to.strftime('%Y-%m-%d %H:%M') if b.booking_to else '',
            b.booking_amount,
            b.payment_mode,
            b.payment_status,
            'Confirmed' if b.is_confirmed else 'Pending',
            b.cancellation_status,
        ])

    return response
