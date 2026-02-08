from django.shortcuts import render
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.http import JsonResponse, HttpResponse, HttpRequest
from django.db import connection
from django.db.models import Count, F, Q
from .models import UserInfos, Branches
import barcode
from barcode.writer import ImageWriter
import io
import os
from django.conf import settings
from django.core.files.base import ContentFile
from django.core.files.storage import default_storage
from django.core.paginator import Paginator
from django.contrib.auth.decorators import login_required
from accounts.decorators import login_required_session



# Create your views here.
def dictfetchall(cursor):
    """Return all rows from a cursor as a list of dicts."""
    columns = [col[0] for col in cursor.description]
    return [
        dict(zip(columns, row))
        for row in cursor.fetchall()
    ]

@login_required(login_url='login')
def home(request):
    qr_regno = request.GET.get("qr_regno", "").strip()
    std_qr_regno = request.GET.get("std_qr_regno", "").strip()
    q = request.GET.get("q", "").strip()

    # ---- Base queryset ----
    staff_qs = UserInfos.objects.select_related("branch").order_by("sl").values(
        "id",
        "sl",
        "name",
        "reg_no",
        "phone",
        "gender",
        branch_name=F("branch__branch"),
    )

    # ---- Filtering ----
    if qr_regno:        
        # staff_qs = staff_qs.filter(Q(qr_url__icontains=qr_regno) | Q(reg_no__icontains=qr_regno))
        staff_qs = staff_qs.filter(Q(qr_url=qr_regno) | Q(reg_no=qr_regno))
    elif std_qr_regno:
        # staff_qs = staff_qs.filter(Q(qr_url__icontains=std_qr_regno) | Q(reg_no__icontains=std_qr_regno))
        staff_qs = staff_qs.filter(Q(qr_url=std_qr_regno) | Q(reg_no=std_qr_regno))
    elif q:
        staff_qs = staff_qs.filter(
            Q(gender__icontains=q)
            | Q(qt_status__icontains=q)
            | Q(name__icontains=q)
            | Q(phone__icontains=q)
            | Q(branch__branch__icontains=q)
            | Q(reg_no__icontains=q)
        )

    # ---- Pagination ----
    per_page = 10
    paginator = Paginator(staff_qs, per_page)
    page_number = request.GET.get("page", 1)

    try:
        staff = paginator.page(page_number)
    except Exception:
        staff = paginator.page(1)

    # ---- Summary counts ----
    # cursor = connection.cursor()
    # cursor.execute("""
    #     SELECT 
    #         SUM(CASE WHEN gender='Male' AND qt_status='Graduate' THEN 1 ELSE 0 END) AS male_grad,
    #         SUM(CASE WHEN gender='Male' AND qt_status='Pro-master' THEN 1 ELSE 0 END) AS male_pro,
    #         SUM(CASE WHEN gender='Female' AND qt_status='Graduate' THEN 1 ELSE 0 END) AS female_grad,
    #         SUM(CASE WHEN gender='Female' AND qt_status='Pro-master' THEN 1 ELSE 0 END) AS female_pro,
    #         SUM(CASE WHEN gender NOT IN ('Male','Female') THEN 1 ELSE 0 END) AS other,
    #         COUNT(*) AS total
    #     FROM user__infos
    # """)
    # counts = dictfetchall(cursor)[0]
    counts = (
        UserInfos.objects.aggregate(
            male_grad=Count("id", filter=Q(gender="Male", qt_status="Graduate")),
            male_pro=Count("id", filter=Q(gender="Male", qt_status="Pro-master")),
            female_grad=Count("id", filter=Q(gender="Female", qt_status="Graduate")),
            female_pro=Count("id", filter=Q(gender="Female", qt_status="Pro-master")),
            other=Count("id", filter=~Q(gender__in=["Male", "Female"])),
            total=Count("id"),
        )
    )

    # ---- Context ----
    return render(
        request,
        "dashboard/home.html",
        {
            "staff": staff,  # paginated queryset
            "counts": counts,
            "MEDIA_URL": settings.MEDIA_URL,
        },
    )