

import calendar
from datetime import date
from .forms import ProfileForm
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth import update_session_auth_hash
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.models import User
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required, user_passes_test
from django.views.decorators.http import require_POST
from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from django.db.models import Q, Count
from django.utils import timezone

from openpyxl import Workbook
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle

from .models import my_application, Activity, FollowUp
from .form import LeadForm
from .forms import FollowUpForm
from .models import UserProfile


# --------------------------------
# 1. Admin Permission
# --------------------------------

def admin_required(view_func):
    return login_required(
        user_passes_test(
            lambda user: user.is_staff,
            login_url='login'
        )(view_func)
    )


# --------------------------------
# 2. Common Login
# --------------------------------

def user_login(request):

    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':

        form = AuthenticationForm(request, data=request.POST)

        if form.is_valid():

            user = form.get_user()
            login(request, user)

            return redirect('dashboard')

        messages.error(request, 'Invalid username or password!')

    else:
        form = AuthenticationForm(request)

    return render(request, 'Login.html', {'form': form})


# --------------------------------
# 3. Logout
# --------------------------------

@login_required
@require_POST
def user_logout(request):

    logout(request)

    return redirect('login')


# --------------------------------
# 4. Admin and Candidate Dashboard
# --------------------------------

@login_required
def dashboard(request):

    if request.user.is_staff:
        leads = my_application.objects.all()
        template_name = 'Dashboard.html'

    else:
        leads = my_application.objects.filter(
            created_by=request.user
        )
        template_name = 'Candidate_Dashboard.html'

    total_leads = leads.count()

    new_leads = leads.filter(status='New').count()
    contacted_leads = leads.filter(status='Contacted').count()
    interested_leads = leads.filter(status='Interested').count()
    converted_leads = leads.filter(status='Converted').count()
    lost_leads = leads.filter(status='Lost').count()

    low_priority = leads.filter(priority='Low').count()
    medium_priority = leads.filter(priority='Medium').count()
    high_priority = leads.filter(priority='High').count()

    pending_leads = (
        new_leads + contacted_leads + interested_leads
    )

    conversion_rate = (
        converted_leads / total_leads * 100
        if total_leads > 0 else 0
    )

    recent_leads = leads.order_by('-created_at')[:5]

    context = {
        'total_leads': total_leads,
        'new_leads': new_leads,
        'contacted_leads': contacted_leads,
        'interested_leads': interested_leads,
        'converted_leads': converted_leads,
        'lost_leads': lost_leads,
        'low_priority': low_priority,
        'medium_priority': medium_priority,
        'high_priority': high_priority,
        'pending_leads': pending_leads,
        'conversion_rate': round(conversion_rate, 1),
        'recent_leads': recent_leads,
    }

    return render(request, template_name, context)


# --------------------------------
# 5. Lead List
# --------------------------------

@login_required
def lead_list(request):

    if request.user.is_staff:
        leads = my_application.objects.all()

    else:
        leads = my_application.objects.filter(
            created_by=request.user
        )

    search = request.GET.get('search', '').strip()
    status = request.GET.get('status', '').strip()

    if search:
        leads = leads.filter(
            Q(name__icontains=search) |
            Q(email__icontains=search) |
            Q(phone__icontains=search) |
            Q(company__icontains=search)
        )

    valid_statuses = {
        value for value, label in my_application.STATUS_CHOICES
    }

    if status in valid_statuses:
        leads = leads.filter(status=status)

    context = {
        'leads': leads,
        'search': search,
        'selected_status': status,
        'status_choices': my_application.STATUS_CHOICES,
    }

    return render(request, 'Lead_list.html', context)


# --------------------------------
# 6. Add Lead
# --------------------------------

@login_required
def lead_create(request):

    if request.method == 'POST':

        form = LeadForm(request.POST)

        if form.is_valid():

            lead = form.save(commit=False)
            lead.created_by = request.user
            lead.save()

            Activity.objects.create(
                lead=lead,
                user=request.user,
                action='Lead Created',
                description=f'{request.user.username} created this lead.'
            )

            messages.success(request, 'Lead added successfully!')

            return redirect('lead_list')

    else:
        form = LeadForm()

    return render(request, 'lead_form.html', {
        'form': form
    })


# --------------------------------
# 7. Lead Details
# --------------------------------

@login_required
def lead_detail(request, pk):

    lead = get_object_or_404(
        my_application,
        pk=pk
    )

    if not request.user.is_staff and lead.created_by_id != request.user.id:

        messages.error(request, 'You cannot view this lead.')

        return redirect('lead_list')

    activities = lead.activities.select_related('user').all()

    return render(request, 'lead_detail.html', {
        'lead': lead,
        'activities': activities
    })


# --------------------------------
# 8. Update Lead - Admin Only
# --------------------------------

@admin_required
def lead_update(request, pk):

    lead = get_object_or_404(
        my_application,
        pk=pk
    )

    if request.method == 'POST':

        old_status = lead.status
        old_assigned_to = lead.assigned_to

        form = LeadForm(
            request.POST,
            instance=lead
        )

        if form.is_valid():

            updated_lead = form.save()

            if old_status != updated_lead.status:

                Activity.objects.create(
                    lead=updated_lead,
                    user=request.user,
                    action='Status Updated',
                    description=(
                        f'Status changed from {old_status} '
                        f'to {updated_lead.status}.'
                    )
                )

            if old_assigned_to != updated_lead.assigned_to:

                assigned_name = (
                    updated_lead.assigned_to.username
                    if updated_lead.assigned_to
                    else 'Nobody'
                )

                Activity.objects.create(
                    lead=updated_lead,
                    user=request.user,
                    action='Lead Assigned',
                    description=f'Lead assigned to {assigned_name}.'
                )

            messages.success(request, 'Lead updated successfully!')

            return redirect('lead_list')

    else:
        form = LeadForm(instance=lead)

    return render(request, 'lead_form.html', {
        'form': form,
        'lead': lead
    })


# --------------------------------
# 9. Delete Lead - Admin Only
# --------------------------------

@admin_required
def lead_delete(request, pk):

    lead = get_object_or_404(
        my_application,
        pk=pk
    )

    if request.method == 'POST':

        lead.delete()

        messages.success(request, 'Lead deleted successfully!')

        return redirect('lead_list')

    return render(request, 'Lead_delete.html', {
        'lead': lead
    })


# --------------------------------
# 10. Candidate Registration
# --------------------------------

def register(request):

    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':

        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        password1 = request.POST.get('password1', '')
        password2 = request.POST.get('password2', '')

        if not username or not email or not password1 or not password2:

            messages.error(request, 'Please fill in all fields!')

            return redirect('register')

        if password1 != password2:

            messages.error(request, 'Passwords do not match!')

            return redirect('register')

        if User.objects.filter(username=username).exists():

            messages.error(request, 'Username already exists!')

            return redirect('register')

        if User.objects.filter(email=email).exists():

            messages.error(request, 'Email already exists!')

            return redirect('register')

        User.objects.create_user(
            username=username,
            email=email,
            password=password1
        )

        messages.success(
            request,
            'Registration successful! Please login.'
        )

        return redirect('login')

    return render(request, 'Register.html')


# --------------------------------
# 11. Follow-up List
# --------------------------------

@login_required
def followup_list(request):

    followups = FollowUp.objects.select_related(
        'lead',
        'created_by'
    )

    if not request.user.is_staff:

        followups = followups.filter(
            created_by=request.user
        )

    today = timezone.localdate()

    upcoming = followups.filter(
        follow_up_date__date__gt=today,
        is_completed=False
    )

    overdue = followups.filter(
        follow_up_date__date__lt=today,
        is_completed=False
    )

    completed = followups.filter(
        is_completed=True
    )

    return render(request, 'followup_list.html', {
        'upcoming': upcoming,
        'overdue': overdue,
        'completed': completed
    })


# --------------------------------
# 12. Add Follow-up
# --------------------------------

@login_required
def followup_create(request, pk):

    lead = get_object_or_404(
        my_application,
        pk=pk
    )

    if not request.user.is_staff and lead.created_by_id != request.user.id:

        messages.error(
            request,
            'You cannot add a reminder for this lead.'
        )

        return redirect('lead_list')

    if request.method == 'POST':

        form = FollowUpForm(request.POST)

        if form.is_valid():

            followup = form.save(commit=False)

            followup.lead = lead
            followup.created_by = request.user

            followup.save()

            Activity.objects.create(
                lead=lead,
                user=request.user,
                action='Follow-up Scheduled',
                description=(
                    'Follow-up scheduled for '
                    f'{followup.follow_up_date:%d %b %Y, %I:%M %p}.'
                )
            )

            messages.success(
                request,
                'Follow-up reminder added!'
            )

            return redirect('followup_list')

    else:
        form = FollowUpForm()

    return render(request, 'followup_form.html', {
        'form': form,
        'lead': lead
    })


# --------------------------------
# 13. Complete Follow-up
# --------------------------------

@login_required
@require_POST
def followup_complete(request, pk):

    followup = get_object_or_404(
        FollowUp,
        pk=pk
    )

    if not request.user.is_staff and followup.created_by_id != request.user.id:

        messages.error(
            request,
            'You cannot update this reminder.'
        )

        return redirect('followup_list')

    if not followup.is_completed:

        followup.is_completed = True

        followup.save(
            update_fields=['is_completed']
        )

        Activity.objects.create(
            lead=followup.lead,
            user=request.user,
            action='Follow-up Completed',
            description=(
                f'Follow-up completed: '
                f'{followup.notes or "Reminder completed."}'
            )
        )

    messages.success(
        request,
        'Follow-up marked as completed!'
    )

    return redirect('followup_list')


# --------------------------------
# 14. Calendar
# --------------------------------

@login_required
def calendar_view(request):

    today = timezone.localdate()

    try:
        year = int(request.GET.get('year', today.year))
        month = int(request.GET.get('month', today.month))
        date(year, month, 1)

    except (TypeError, ValueError):
        year = today.year
        month = today.month

    cal = calendar.Calendar(firstweekday=6)

    month_days = cal.monthdayscalendar(year, month)

    followups = FollowUp.objects.filter(
        follow_up_date__year=year,
        follow_up_date__month=month
    ).select_related('lead', 'created_by')

    leads = my_application.objects.filter(
        follow_up_date__year=year,
        follow_up_date__month=month
    )

    if not request.user.is_staff:

        followups = followups.filter(
            created_by=request.user
        )

        leads = leads.filter(
            created_by=request.user
        )

    followups_by_day = {}

    for followup in followups:

        day = followup.follow_up_date.day

        followups_by_day.setdefault(
            day, []
        ).append(followup)

    lead_dates_by_day = {}

    for lead in leads:

        if lead.follow_up_date:

            day = lead.follow_up_date.day

            lead_dates_by_day.setdefault(
                day, []
            ).append(lead)

    weeks = []

    for week in month_days:

        week_data = []

        for day in week:

            week_data.append({
                'day': day,
                'followups': followups_by_day.get(day, []) if day else [],
                'lead_dates': lead_dates_by_day.get(day, []) if day else [],
            })

        weeks.append(week_data)

    previous_month = month - 1
    previous_year = year

    if previous_month == 0:

        previous_month = 12
        previous_year -= 1

    next_month = month + 1
    next_year = year

    if next_month == 13:

        next_month = 1
        next_year += 1

    context = {
        'weeks': weeks,
        'month': month,
        'month_name': calendar.month_name[month],
        'year': year,
        'today': today,
        'previous_month': previous_month,
        'previous_year': previous_year,
        'next_month': next_month,
        'next_year': next_year,
    }

    return render(request, 'calendar.html', context)


# --------------------------------
# 15. Reports - Admin Only
# --------------------------------

@admin_required
def reports(request):

    total_leads = my_application.objects.count()

    status_data = list(
        my_application.objects.values('status')
        .annotate(total=Count('id'))
        .order_by('status')
    )

    priority_data = list(
        my_application.objects.values('priority')
        .annotate(total=Count('id'))
        .order_by('priority')
    )

    monthly_data = list(
        my_application.objects
        .extra(
            select={
                'month': "DATE_FORMAT(created_at, '%%Y-%%m')"
            }
        )
        .values('month')
        .annotate(total=Count('id'))
        .order_by('month')
    )

    monthly_data.reverse()

    converted_leads = my_application.objects.filter(
        status='Converted'
    ).count()

    lost_leads = my_application.objects.filter(
        status='Lost'
    ).count()

    conversion_rate = (
        converted_leads / total_leads * 100
        if total_leads > 0 else 0
    )

    report_data = {
        'status_labels': [
            item['status'] for item in status_data
        ],

        'status_values': [
            item['total'] for item in status_data
        ],

        'priority_labels': [
            item['priority'] for item in priority_data
        ],

        'priority_values': [
            item['total'] for item in priority_data
        ],

        'monthly_labels': [
            item['month'] for item in monthly_data
        ],

        'monthly_values': [
            item['total'] for item in monthly_data
        ],
    }

    context = {
        'total_leads': total_leads,
        'converted_leads': converted_leads,
        'lost_leads': lost_leads,
        'conversion_rate': round(conversion_rate, 1),
        'report_data': report_data,
    }

    return render(request, 'reports.html', context)


# --------------------------------
# 16. Export Excel
# --------------------------------

@login_required
def export_excel(request):

    if request.user.is_staff:

        leads = my_application.objects.all()

    else:

        leads = my_application.objects.filter(
            created_by=request.user
        )

    workbook = Workbook()

    sheet = workbook.active

    sheet.title = 'SmartLead Reports'

    headers = [
        'ID',
        'Name',
        'Email',
        'Phone',
        'Company',
        'Source',
        'Status',
        'Priority',
        'Follow-up Date',
        'Lead Score'
    ]

    sheet.append(headers)

    for lead in leads:

        sheet.append([
            lead.id,
            lead.name,
            lead.email,
            lead.phone,
            lead.company or '',
            lead.source,
            lead.status,
            lead.priority,
            str(lead.follow_up_date or ''),
            lead.lead_score
        ])

    response = HttpResponse(
        content_type=(
            'application/vnd.openxmlformats-officedocument.'
            'spreadsheetml.sheet'
        )
    )

    response['Content-Disposition'] = (
        'attachment; filename="SmartLead_Reports.xlsx"'
    )

    workbook.save(response)

    return response


# --------------------------------
# 17. Export PDF
# --------------------------------

@login_required
def export_pdf(request):

    if request.user.is_staff:

        leads = my_application.objects.all()

    else:

        leads = my_application.objects.filter(
            created_by=request.user
        )

    response = HttpResponse(
        content_type='application/pdf'
    )

    response['Content-Disposition'] = (
        'attachment; filename="SmartLead_Reports.pdf"'
    )

    document = SimpleDocTemplate(
        response,
        pagesize=landscape(A4)
    )

    data = [[
        'ID',
        'Name',
        'Email',
        'Phone',
        'Company',
        'Status',
        'Priority',
        'Score'
    ]]

    for lead in leads:

        data.append([
            str(lead.id),
            lead.name,
            lead.email,
            lead.phone,
            lead.company or '-',
            lead.status,
            lead.priority,
            str(lead.lead_score)
        ])

    table = Table(
        data,
        repeatRows=1
    )

    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#4f46e5')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTSIZE', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
    ]))

    document.build([table])

    return response

@login_required
def profile_view(request):

    profile, created = UserProfile.objects.get_or_create(
        user=request.user
    )

    if request.method == 'POST':

        form = ProfileForm(
            request.POST,
            instance=request.user
        )

        if form.is_valid():
            form.save()

            selected_avatar = request.POST.get('avatar')

            if selected_avatar in ['male', 'female']:
                profile.avatar = selected_avatar
                profile.save()

            messages.success(
                request,
                'Profile updated successfully!'
            )

            return redirect('profile')

    else:
        form = ProfileForm(instance=request.user)

    return render(request, 'profile.html', {
        'form': form,
        'profile': profile,
    })


@login_required
def PassKey_view(request):

    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)

        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)

            messages.success(request, 'Password changed successfully!')
            return redirect('settings')

    else:
        form = PasswordChangeForm(request.user)

    return render(request, 'PassKey.html', {'form': form})

@login_required
def leaderboard(request):

    candidates = User.objects.filter(
        is_staff=False,
        is_active=True
    ).annotate(
        total_leads=Count('leads', distinct=True),
        converted_leads=Count(
            'leads',
            filter=Q(leads__status='Converted'),
            distinct=True
        )
    ).order_by('-converted_leads', '-total_leads')

    for candidate in candidates:
        if candidate.total_leads > 0:
            candidate.conversion_rate = round(
                candidate.converted_leads / candidate.total_leads * 100, 1
            )
        else:
            candidate.conversion_rate = 0

        candidate.achievements = []

        converted = candidate.converted_leads

        if converted >= 1:
            candidate.achievements.append('🌟 First Conversion')

        if converted >= 5:
            candidate.achievements.append('🥉 Rising Star')

        if converted >= 10:
            candidate.achievements.append('🥈 Sales Champion')

        if converted >= 25:
            candidate.achievements.append('🏆 Elite Performer')

    return render(request, 'leaderboard.html', {
        'candidates': candidates
    })
