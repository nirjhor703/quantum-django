from django.shortcuts import render
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.views.decorators.csrf import csrf_exempt
import json
from django.http import JsonResponse, HttpResponse, HttpRequest
from django.db import connection
from django.db.models import F, Q
from django.db.models import Count, Case, When, IntegerField, Q
import treepoem
from .models import UserInfos, Branches, Events, EventUserLists, Attendences,AttendenceTemps,EventSchedules
import barcode
from barcode.writer import ImageWriter
import io
import os
from django.conf import settings
from django.core.files.base import ContentFile
from django.core.files.storage import default_storage
from django.core.paginator import Paginator
from django.db import IntegrityError
from django.utils.timezone import now
from django.utils import timezone
from django.shortcuts import get_object_or_404
from django.http import HttpResponseBadRequest
from datetime import datetime
import base64
from io import BytesIO
from barcode.codex import Code128
from PIL import Image

from PIL.Image import LANCZOS
import re

from .bulk_reg_export import build_bulk_reg_pdf, build_bulk_reg_xlsx, participant_image_path


os.environ["PATH"] += os.pathsep + r"C:\Program Files\gs\gs10.06.0\bin"
os.environ["GS_PROG"] = r"C:\Program Files\gs\gs10.06.0\bin\gswin64c.exe"
from accounts.decorators import login_required_session



@csrf_exempt

def dictfetchall(cursor):
    """Return all rows from a cursor as a list of dicts."""
    columns = [col[0] for col in cursor.description]
    return [
        dict(zip(columns, row))
        for row in cursor.fetchall()
    ]

# Create your views here.
def add(request):    
    return render(request,"healing/add.html")


def edit(request):    
    return render(request,"healing/edit.html")

def hello(request):    
    return render(request,"emp/hello.html")

def attendance_temp_update_form(request):
    qr_url = request.GET.get('qr_url')
    event_id = request.GET.get("event_id", "").strip()
    att_date = request.GET.get('attn_date')
    print("DEBUG --- qr_url>>>>:", qr_url)

    events = Events.objects.all().order_by("name")

    # return render(request,"healing/attendance_temp_update_form.html")
    return render(request, "healing/attendance_temp_update_form.html", {
        "qr_url": qr_url,
        "att_date": att_date,
        "event_id": event_id,
        "events": events,

        })

def update_qr_from_temp(request):
    if request.method == 'POST':
        regno = request.POST.get('regno')
        qrurl = request.POST.get('qrurl')

        print("DEBUG --- regno>>>>:", regno)
        print("DEBUG --- qr_url>>>>:", qrurl)

        try:
            # Check for duplicates
            cursor = connection.cursor()
            base_sql = """
                SELECT reg_no
                FROM user__infos
                WHERE reg_no = %s AND qr_url = ''
            """
            params = [regno]

            # ✅ Execute query
            cursor.execute(base_sql, params)
            search_regno = dictfetchall(cursor)

            if len(search_regno) > 0:
                print("DEBUG --- exists") 
                #----------------------------------------------------------------
                # UPDATE
                cursor = connection.cursor()
                base_sql = """
                    UPDATE 
                        user__infos
                        SET qr_url = %s
                    WHERE reg_no = %s AND qr_url = ''
                """
                params = [qrurl,regno]

                # ✅ Execute query
                cursor.execute(base_sql, params)
                # participant_info = dictfetchall(cursor)
                #----------------------------------------------------------------
                # DELETE
                cursor = connection.cursor()
                base_sql = """
                    DELETE 
                    FROM attendence__temps
                    WHERE qr_url = %s
                """
                params = [qrurl]

                # ✅ Execute query
                cursor.execute(base_sql, params)                
                #----------------------------------------------------------------
                return JsonResponse({"status": "success", "message": "✅ Update participant successfull >> QR URL {regno}"})            
            else:
                return JsonResponse({"status": "notfound", "message": "Invalid Reg-No or QR-URL is not empty."})            


        except Exception as e:
            return JsonResponse({"status": "error", "message": str(e)})


    # return JsonResponse({
    #     'status': 'success',
    #     'message': f'✅ Update participant successfull >> QR URL {regno}'
    # })


def search_participant_regno(request):
    regno = request.GET.get("regno", "").strip()

    print("DEBUG --- regno:", regno)
    #----------------------------------------------------------------
    cursor = connection.cursor()
    base_sql = """
        SELECT 
            ui.sl, ui.reg_no, ui.qr_url, ui.name AS u_name, ui.phone, ui.gender, ui.qt_status,
            b.branch AS branch
        FROM user__infos ui
        LEFT JOIN branches b ON ui.branch = b.id
        WHERE ui.reg_no = %s
    """
    params = [regno]

    # ✅ Execute query
    cursor.execute(base_sql, params)
    participant_info = dictfetchall(cursor) 
    #----------------------------------------------------------------
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({
            "participant_info": participant_info,
        
        })

def search_participant(request):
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
        "healing/search_participant.html",
        {
            "staff": staff,  # paginated queryset
            "counts": counts,
            "MEDIA_URL": settings.MEDIA_URL,
        },
    )

    # return render(request,"healing/search_participant.html")


def _parse_reg_numbers(raw_value):
    """Accept pasted registration numbers separated by lines, commas or whitespace."""
    values = [value.strip() for value in re.split(r"[\s,;]+", raw_value or "") if value.strip()]
    unique = []
    seen = set()
    for value in values:
        key = value.casefold()
        if key not in seen:
            seen.add(key)
            unique.append(value)
    return unique[:1000]


def _bulk_reg_participants(reg_numbers):
    participants = UserInfos.objects.select_related("branch").filter(reg_no__in=reg_numbers)
    participant_map = {participant.reg_no.casefold(): participant for participant in participants}
    rows = []
    for entered_reg_no in reg_numbers:
        participant = participant_map.get(entered_reg_no.casefold())
        if not participant:
            continue
        image_path, image_url = participant_image_path(participant)
        rows.append({
            "participant": participant,
            "image_path": image_path,
            "image_url": image_url,
        })
    return rows


@login_required_session
def bulk_reg_search(request):
    raw_reg_numbers = request.POST.get("reg_numbers", "") if request.method == "POST" else ""
    reg_numbers = _parse_reg_numbers(raw_reg_numbers)
    rows = _bulk_reg_participants(reg_numbers) if reg_numbers else []
    found = {row["participant"].reg_no.casefold() for row in rows}
    missing = [number for number in reg_numbers if number.casefold() not in found]
    return render(request, "healing/bulk_reg_search.html", {
        "reg_numbers": raw_reg_numbers,
        "rows": rows,
        "missing": missing,
        "searched": request.method == "POST",
    })


@login_required_session
def bulk_reg_download(request, export_format):
    if request.method != "POST":
        return HttpResponseBadRequest("Please submit registration numbers first.")

    reg_numbers = _parse_reg_numbers(request.POST.get("reg_numbers", ""))
    if not reg_numbers:
        return HttpResponseBadRequest("No registration numbers were provided.")
    rows = _bulk_reg_participants(reg_numbers)
    if not rows:
        return HttpResponseBadRequest("No matching participants were found.")

    if export_format == "pdf":
        content = build_bulk_reg_pdf(rows)
        content_type = "application/pdf"
        filename = "participants-by-reg-no.pdf"
    elif export_format == "xlsx":
        content = build_bulk_reg_xlsx(rows)
        content_type = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        filename = "participants-by-reg-no.xlsx"
    else:
        return HttpResponseBadRequest("Unsupported download format.")

    response = HttpResponse(content, content_type=content_type)
    response["Content-Disposition"] = f'attachment; filename="{filename}"'
    return response

def save_from_list(request):
    if request.method == 'POST':
        try:
            # event_id = request.POST.get('event_id')
            event_id = request.POST.get("event", "").strip()
            reg_list_json = request.POST.get('reg_list')

            if not event_id:
                return JsonResponse({'status': 'error', 'message': '❌ Event ID is missing'})
            
            reg_list = json.loads(reg_list_json) if reg_list_json else []

            today = timezone.now().date()
            inserted = 0
            skipped = 0
            not_found = 0  # For reg_no not in UserInfos

            for reg_no in reg_list:
                # ✅ Check if reg_no exists in UserInfos table
                if not UserInfos.objects.filter(reg_no=reg_no).exists():
                    not_found += 1
                    continue

                # check if already exists for this event and date
                exists = EventUserLists.objects.filter(
                    event_id=event_id,
                    reg_no_id=reg_no
                    # date=today
                ).exists()

                if not exists:
                    EventUserLists.objects.create(
                        event_id=event_id,
                        reg_no_id=reg_no
                        # date=today
                    )
                    inserted += 1
                else:
                    skipped += 1

            return JsonResponse({
                'status': 'success',
                'message': (
                    f"✅ Inserted: {inserted} \n "
                    f"⏩ Skipped (already exists): {skipped} \n"
                    f"❌ Not found in UserInfos: {not_found}"
                )
            })

        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)})

    return JsonResponse({'status': 'error', 'message': 'Invalid request method'})

def save_attendance_from_signature(request):
    if request.method == 'POST':
        try:
            schedule_date = request.POST.get('att_date')
            event_id = request.POST.get("event", "").strip()
            reg_list_json = request.POST.get('reg_list')
           
            reg_list = json.loads(reg_list_json) if reg_list_json else []

            today = timezone.now().date()
            inserted = 0
            skipped = 0
            not_found = 0  # For reg_no not in UserInfos

            for reg_no in reg_list:
                # ✅ Check if reg_no exists in UserInfos table
                if not UserInfos.objects.filter(reg_no=reg_no).exists():
                    not_found += 1
                    continue

                # check if already exists for this event and date
                exists = Attendences.objects.filter(
                    event_id=event_id,
                    reg_no_id=reg_no,
                    date=schedule_date
                ).exists()

                if not exists:
                    Attendences.objects.create(
                        event_id=event_id,
                        reg_no_id=reg_no,
                        date=schedule_date
                    )
                    inserted += 1
                else:
                    skipped += 1

            return JsonResponse({
                'status': 'success',
                'message': (
                    f"✅ Inserted: {inserted} \n "
                    f"⏩ Skipped (already exists): {skipped} \n"
                    f"❌ Not found in UserInfos: {not_found}"
                )
            })

        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)})

    return JsonResponse({'status': 'error', 'message': 'Invalid request method'})


from django.core.paginator import Paginator
from django.utils import timezone
from django.http import JsonResponse
from .models import EventSchedules, Events

def event_schedule(request):

    rows = int(request.GET.get("rows", 15))  # set default rows

    if request.method == "POST":
        selected_event_id = request.POST.get("event")
        schedule_date = request.POST.get("date")

        if EventSchedules.objects.filter(event_id=selected_event_id, date=schedule_date).exists():
            return JsonResponse({"status":"exists","message":"Already exists!"})

        EventSchedules.objects.create(
            event_id = selected_event_id,
            date = schedule_date,
            status = 0,
            added_at = timezone.now()
        )

        # paginator for last page
        schedules_qs = EventSchedules.objects.all().order_by('id')
        paginator = Paginator(schedules_qs, rows)
        last_page = paginator.num_pages

        return JsonResponse({
            "status":"success",
            "message":"Saved successfully!",
            "redirect_page": last_page  # 🔹 add last_page here
        })


    # ------------------ GET block ------------------
    page = request.GET.get("page", 1)
    schedules_qs = EventSchedules.objects.select_related('event').order_by('id')
    paginator = Paginator(schedules_qs, rows)
    schedules = paginator.get_page(page)

    events = Events.objects.filter(status=1)

    return render(request, "healing/event_schedule.html", {
        "schedules": schedules,     # for template loop
        "events": events,
        "rows_per_page": rows
    })


def events_schedule_list(request):
    rows = int(request.GET.get("limit", 20))
    offset = int(request.GET.get("offset", 0))
    
    schedules_qs = EventSchedules.objects.select_related('event').order_by('id')
    paginator = Paginator(schedules_qs, rows)

    # calculate last page
    last_page = paginator.num_pages

    page = request.GET.get("page")
    if not page:
        page = last_page   # show last page by default
    schedules = paginator.get_page(page)

    total = schedules_qs.count()
    schedules = schedules_qs[offset:offset+rows]

    data = [{
        "id": e.id,
        "event": e.event.name,
        "date": str(e.date)
    } for e in schedules]

    return JsonResponse({"total": total, "rows": data, "redirect_page": last_page})

    
def get_event_schedule(request, id):
    e = get_object_or_404(EventSchedules, id=id)
    return JsonResponse({
        "id": e.id,
        "event": e.event_id,
        "date": str(e.date)
    })

def update_event_schedule(request):
    if request.method=="POST":
        eid = request.POST.get("id")
        e = get_object_or_404(EventSchedules, id=eid)
        e.event_id = request.POST.get("event")
        e.date = request.POST.get("date")
        e.updated_at = timezone.now()
        e.save()
        return JsonResponse({"status":"success","message":"Updated!"})

def delete_event_schedule(request, id):
    e = get_object_or_404(EventSchedules, id=id)
    e.delete()
    return JsonResponse({"status":"success"})

    
def tag_participant_to_event_show(request):
    selected_event_id = request.GET.get("event", "").strip()
    all_search_left = request.GET.get('all_search_left', '').strip()
    all_search_right = request.GET.get('all_search_right', '').strip()
    offset = int(request.GET.get("offset", 0))
    limit = int(request.GET.get("limit", 20))

    print("DEBUG --- Event:", selected_event_id)
    print("DEBUG --- all_search_right:", all_search_right) 
    print("DEBUG --- all_search_left:", all_search_left) 

    # ✅ If no event selected, don't run SQL
    # if not selected_event_id:
    #     return JsonResponse({
    #         "data_all": [],
    #         "data_left": [],
    #         "count": 0,
    #         "message": "No event selected"
    #     })
    
    events = Events.objects.all().order_by("name")

    ############################################################
    # cursor = connection.cursor()
    # base_sql = """
    #     SELECT 
    #         ui.sl, ui.reg_no, ui.qr_url, ui.name AS u_name, ui.phone, ui.gender, ui.qt_status,
    #         b.branch AS branch
    #     FROM user__infos ui
    #     LEFT JOIN branches b ON ui.branch = b.id
    #     WHERE ui.reg_no in (select reg_no from event__user__lists where event_id =  %s)
    #     ORDER BY ui.sl
    #     LIMIT %s OFFSET %s
    # """
    # params = [selected_event_id, limit, offset]
   
    # cursor.execute(base_sql, params)
    # event_participant_list_for_left = dictfetchall(cursor)      
    ############################################################
    cursor = connection.cursor()
    base_sql = """
        SELECT 
            ui.sl, ui.reg_no, ui.qr_url, ui.name AS u_name, ui.phone, ui.gender, ui.qt_status,
            b.branch AS branch
        FROM user__infos ui
        LEFT JOIN branches b ON ui.branch = b.id
        WHERE ui.reg_no in (select reg_no from event__user__lists where event_id =  %s)
    """
    params = [selected_event_id]
   
    # ✅ Add search condition if needed
    if all_search_left:
        base_sql += " AND (ui.reg_no LIKE %s OR ui.name LIKE %s OR ui.phone LIKE %s OR b.branch LIKE %s)"
        params.extend([f'%{all_search_left}%', f'%{all_search_left}%', f'%{all_search_left}%', f'%{all_search_left}%'])

    # ✅ Add order and pagination
    base_sql += " ORDER BY ui.sl ASC LIMIT %s OFFSET %s"
    params.extend([limit, offset])

    # ✅ Execute query
    cursor.execute(base_sql, params)
    event_participant_list_for_left = dictfetchall(cursor) 

    ############################################################
    # cursor = connection.cursor()
    # base_sql = """
    #     SELECT 
    #         ui.sl, ui.reg_no, ui.qr_url, ui.name AS u_name, ui.phone, ui.gender, ui.qt_status,
    #         b.branch AS branch
    #     FROM user__infos ui
    #     LEFT JOIN branches b ON ui.branch = b.id
    #     WHERE ui.reg_no not in (select reg_no from event__user__lists where event_id =  %s)
    #     ORDER BY ui.sl
    #     LIMIT %s OFFSET %s
    # """
    # params = [selected_event_id, limit, offset]

    # cursor.execute(base_sql, params)
    # event_participant_list_all = dictfetchall(cursor)

    ############################################################

    ############################################################
    cursor = connection.cursor()
    base_sql = """
        SELECT 
            ui.sl, ui.reg_no, ui.qr_url, ui.name AS u_name, ui.phone, ui.gender, ui.qt_status,
            b.branch AS branch
        FROM user__infos ui
        LEFT JOIN branches b ON ui.branch = b.id
        WHERE ui.reg_no not in (select reg_no from event__user__lists where event_id =  %s)
    """
    params = [selected_event_id]
    
    # ✅ Add search condition if needed
    if all_search_right:
        base_sql += " AND (ui.reg_no LIKE %s OR ui.name LIKE %s OR ui.phone LIKE %s OR b.branch LIKE %s)"
        params.extend([f'%{all_search_right}%', f'%{all_search_right}%', f'%{all_search_right}%', f'%{all_search_right}%'])

    # ✅ Add order and pagination
    base_sql += " ORDER BY ui.sl ASC LIMIT %s OFFSET %s"
    params.extend([limit, offset])

    # ✅ Execute query
    cursor.execute(base_sql, params)
    event_participant_list_all = dictfetchall(cursor)

    ############################################################

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({
            "data_all": event_participant_list_all,
            "data_left": event_participant_list_for_left,
            # "data_search_left": event_participant_list_all_search_left,
            # "data_search_right": event_participant_list_all_search_right,
            "count": len(event_participant_list_all),            
        })
    
    # ✅ Otherwise → render HTML page
    return render(request, "healing/tag_participant_to_event/base.html", {
        "events": events,
        "event_participant_list_all": event_participant_list_all,
        "event_participant_list_for_left": event_participant_list_for_left,
    })

def attendance_list_right(request):
    selected_event_id = request.GET.get("event", "").strip()
    schedule_date = request.GET.get('att_date')
    all_search_right = request.GET.get('all_search_right', '').strip()
    offset = int(request.GET.get("offset", 0))
    limit = int(request.GET.get("limit", 20))

    print("DEBUG --- Event:", selected_event_id)
    print("DEBUG --- Date:", schedule_date)
    print("DEBUG --- all_search_right:", all_search_right) 

    # ✅ If no event selected, don't run SQL
    # if not selected_event_id:
    #     return JsonResponse({
    #         "data_all": [],
    #         "data_left": [],
    #         "count": 0,
    #         "message": "No event selected"
    #     })
    
    # events = Events.objects.all().order_by("name")


    cursor = connection.cursor()
    base_sql = """
        SELECT 
            ui.sl,
            ui.reg_no,
            ui.qr_url,
            ui.name AS u_name,
            ui.phone,
            ui.gender,
            ui.qt_status,
            b.branch AS branch
        FROM user__infos ui
        LEFT JOIN branches b ON ui.branch = b.id
        WHERE ui.reg_no IN (
            SELECT reg_no 
            FROM attendences 
            WHERE event_id = %s 
            AND `date` = %s
        )
    """
    params = [selected_event_id, schedule_date]

    # ✅ Add search filter
    if all_search_right:
        base_sql += " AND (ui.reg_no LIKE %s OR ui.name LIKE %s OR ui.phone LIKE %s OR b.branch LIKE %s)"
        params.extend([f'%{all_search_right}%', f'%{all_search_right}%', f'%{all_search_right}%', f'%{all_search_right}%'])

    # ✅ Add order and pagination (MySQL style)
    base_sql += " ORDER BY ui.sl ASC LIMIT %s OFFSET %s"
    params.extend([limit, offset])

    # ✅ Execute
    cursor.execute(base_sql, params)
    event_participant_list_all = dictfetchall(cursor)
    ############################################################

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({
            "data_all": event_participant_list_all,
            "count": len(event_participant_list_all),            
        })
    

def attendance_remove(request):
    if request.method == "POST":        
        event_id = request.POST.get('event')
        reg_no = request.POST.get('reg_no')
        att_date = request.POST.get('att_date')

        offset = int(request.GET.get('offset', 0))
        limit = int(request.GET.get('limit', 30))

        print("DEBUG --- Event:-->>>", event_id)  

        cursor = connection.cursor()
        cursor.execute("""
            DELETE 
            FROM attendences             
            WHERE event_id = %s AND reg_no = %s AND `date` = %s
            """, [event_id, reg_no, att_date])

        return JsonResponse({
            'status': 'success',
            'message': f'✅ Attendance removed for {reg_no}'
        })

    return JsonResponse({'status': 'error', 'message': 'Invalid request'}, status=400)   
     
def attendance_remove_from_temp(request):
    if request.method == "POST": 
        att_date = request.POST.get('att_date')    
        event_id = request.POST.get('event')
        qr_url = request.POST.get('qr_url')        

        offset = int(request.GET.get('offset', 0))
        limit = int(request.GET.get('limit', 30))

        print("DEBUG --- Event:-->>>", event_id)  
        print("DEBUG --- qr url:-->>>", qr_url)  

        cursor = connection.cursor()
        cursor.execute("""
            DELETE 
            FROM attendence__temps             
            WHERE event_id = %s AND `date` = %s AND qr_url = %s
            """, [event_id, att_date, qr_url])

        return JsonResponse({
            'status': 'success',
            'message': f'✅ Attendance removed from temp.'
        })

    return JsonResponse({'status': 'error', 'message': 'Invalid request'}, status=400)        

        # cursor = connection.cursor()
        # base_sql = """
        #     SELECT 
        #         ui.sl, ui.reg_no, ui.qr_url, ui.name AS u_name, ui.phone, ui.gender, ui.qt_status,
        #         b.branch AS branch
        #     FROM user__infos ui
        #     LEFT JOIN branches b ON ui.branch = b.id
        #     WHERE ui.reg_no in (select reg_no from event__user__lists where event_id =  %s)
        # """
        # params = [event_id]

        # # ✅ Execute query
        # cursor.execute(base_sql, params)
        # event_participant_list_for_left = dictfetchall(cursor)      

        # if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        #     return JsonResponse({
        #         "data_left": event_participant_list_for_left,
        #         "count": len(event_participant_list_for_left),            
        #     })


def tag_participant_to_event_show_right(request):
    selected_event_id = request.GET.get("event", "").strip()
    all_search_right = request.GET.get('all_search_right', '').strip()
    offset = int(request.GET.get("offset", 0))
    limit = int(request.GET.get("limit", 20))

    print("DEBUG --- Event:", selected_event_id)
    print("DEBUG --- all_search_right:", all_search_right) 

    # ✅ If no event selected, don't run SQL
    # if not selected_event_id:
    #     return JsonResponse({
    #         "data_all": [],
    #         "data_left": [],
    #         "count": 0,
    #         "message": "No event selected"
    #     })
    
    events = Events.objects.all().order_by("name")


    cursor = connection.cursor()
    base_sql = """
        SELECT 
            ui.sl, ui.reg_no, ui.qr_url, ui.name AS u_name, ui.phone, ui.gender, ui.qt_status,
            b.branch AS branch
        FROM user__infos ui
        LEFT JOIN branches b ON ui.branch = b.id
        WHERE ui.reg_no not in (select reg_no from event__user__lists where event_id =  %s)
    """
    params = [selected_event_id]
    
    # ✅ Add search condition if needed
    if all_search_right:
        base_sql += " AND (ui.reg_no LIKE %s OR ui.name LIKE %s OR ui.phone LIKE %s OR b.branch LIKE %s)"
        params.extend([f'%{all_search_right}%', f'%{all_search_right}%', f'%{all_search_right}%', f'%{all_search_right}%'])

    # ✅ Add order and pagination
    base_sql += " ORDER BY ui.sl ASC OFFSET %s ROWS FETCH NEXT %s ROWS ONLY"
    params.extend([offset, limit])

    # ✅ Execute query
    cursor.execute(base_sql, params)
    event_participant_list_all = dictfetchall(cursor)

    ############################################################

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({
            "data_all": event_participant_list_all,
            "count": len(event_participant_list_all),            
        })
    
    # ✅ Otherwise → render HTML page
    return render(request, "healing/tag_participant_to_event/base.html", {
        "events": events,
        "event_participant_list_all": event_participant_list_all,
    })

def tag_participant_to_event_show_left(request):
    selected_event_id = request.GET.get("event", "").strip()
    all_search_left = request.GET.get('all_search_left', '').strip()
    offset = int(request.GET.get("offset", 0))
    limit = int(request.GET.get("limit", 20))

    print("DEBUG --- Event:", selected_event_id)
    print("DEBUG --- all_search_left:", all_search_left) 

    events = Events.objects.all().order_by("name")

    cursor = connection.cursor()
    base_sql = """
        SELECT 
            ui.sl, ui.reg_no, ui.qr_url, ui.name AS u_name, ui.phone, ui.gender, ui.qt_status,
            b.branch AS branch
        FROM user__infos ui
        LEFT JOIN branches b ON ui.branch = b.id
        WHERE ui.reg_no in (select reg_no from event__user__lists where event_id =  %s)
    """
    params = [selected_event_id]
   
    # ✅ Add search condition if needed
    if all_search_left:
        base_sql += " AND (ui.reg_no LIKE %s OR ui.name LIKE %s OR ui.phone LIKE %s OR b.branch LIKE %s)"
        params.extend([f'%{all_search_left}%', f'%{all_search_left}%', f'%{all_search_left}%', f'%{all_search_left}%'])

    # ✅ Add order and pagination
    base_sql += " ORDER BY ui.sl ASC OFFSET %s ROWS FETCH NEXT %s ROWS ONLY"
    params.extend([offset, limit])

    # ✅ Execute query
    cursor.execute(base_sql, params)
    event_participant_list_for_left = dictfetchall(cursor) 

    ############################################################

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({
            "data_left": event_participant_list_for_left,
        })
    
    # ✅ Otherwise → render HTML page
    return render(request, "healing/tag_participant_to_event/base.html", {
        "events": events,
        "event_participant_list_for_left": event_participant_list_for_left,
    })

        
def tag_participant_remove(request):
    if request.method == "POST":        
        event_id = request.POST.get('event')
        reg_no = request.POST.get('reg_no')

        offset = int(request.GET.get('offset', 0))
        limit = int(request.GET.get('limit', 30))

        print("DEBUG --- Event:", event_id)  

        cursor = connection.cursor()
        cursor.execute("""
            DELETE 
            FROM event__user__lists            
            WHERE event_id = %s AND reg_no = %s
            """, [event_id, reg_no])

        cursor = connection.cursor()
        base_sql = """
            SELECT 
                ui.sl, ui.reg_no, ui.qr_url, ui.name AS u_name, ui.phone, ui.gender, ui.qt_status,
                b.branch AS branch
            FROM user__infos ui
            LEFT JOIN branches b ON ui.branch = b.id
            WHERE ui.reg_no in (select reg_no from event__user__lists where event_id =  %s)
        """
        params = [event_id]

        # ✅ Execute query
        cursor.execute(base_sql, params)
        event_participant_list_for_left = dictfetchall(cursor)      

        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({
                "data_left": event_participant_list_for_left,
                "count": len(event_participant_list_for_left),            
            })

def tag_participant_to_event(request):
    if request.method == "POST":
        event_id = request.POST.get('event')
        reg_no = request.POST.get('reg_no')          

        print("DEBUG --- reg_no:", reg_no)

        try:
            # Check for duplicates
            exists = EventUserLists.objects.filter(
                event_id=event_id,
                reg_no_id=reg_no,
            ).exists()

            if exists:
                print("DEBUG --- exists")
                return JsonResponse({"status": "exists", "message": "Attendance already marked."})                

            # Save new record
            EventUserLists.objects.create(
                event_id=event_id,
                reg_no_id=reg_no,
            )
            print("DEBUG --- success")
            return JsonResponse({"status": "success", "message": "Attendance saved successfully!!"})            
        except Exception as e:
            return JsonResponse({"status": "error", "message": str(e)})

    # Handle GET (AJAX load)
    event_id = request.GET.get('event')  # get from query params

    cursor = connection.cursor()
    base_sql = """
        SELECT 
            ui.sl, ui.reg_no, ui.qr_url, ui.name AS u_name, ui.phone, ui.gender, ui.qt_status,
            b.branch AS branch
        FROM user__infos ui
        LEFT JOIN branches b ON ui.branch = b.id
        WHERE ui.reg_no in (select reg_no from event__user__lists where event_id =  %s)
    """
    params = [event_id]

    # ✅ Execute query
    cursor.execute(base_sql, params)
    event_participant_list_for_left = dictfetchall(cursor)
    print("DEBUG --- Event for :", event_id)

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({
            "data": event_participant_list_for_left,
            "count": len(event_participant_list_for_left),            
        })                   

    # return JsonResponse({"status": "failed", "message": "Invalid request"})

def get_events(request):
    events = Events.objects.all().order_by("name")
    events_list = list(events.values("id", "name", "all")) 
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({
            "events": events_list,     
        })
    
def get_events_schedule(request):
    schedule_date = request.GET.get('att_date')
    print("DEBUG --- schedule_date:", schedule_date)

    # if not schedule_date:
    #     return JsonResponse({"events": [], "message": "No date provided"})

    # try:
    #     # convert format if DB stores as dd/mm/yyyy
    #     from datetime import datetime
    #     formatted_date = datetime.strptime(schedule_date, "%Y-%m-%d").strftime("%d/%m/%Y")
    # except ValueError:
    #     formatted_date = schedule_date  # if already in correct format

    # print("DEBUG --- formatted_date:", formatted_date)

    cursor = connection.cursor()
    base_sql = """        
        SELECT * FROM events
        WHERE id IN (
        SELECT event_id FROM event__schedules 
        WHERE date = %s)
        """
    cursor.execute(base_sql, [schedule_date])
    events_list = dictfetchall(cursor)

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({
            "events": events_list,     
        })
    
def event_participant_list(request):
    # Get page & limit from request (default: 0–30)
    all_search = request.GET.get('all_search', '').strip()
    offset = int(request.GET.get('offset', 0))
    limit = int(request.GET.get('limit', 30))
   
    selected_event_id = request.GET.get("event", "").strip()
    
    cursor = connection.cursor()

    # ✅ Build base SQL query
    base_sql = """
        SELECT 
            ui.sl, ui.reg_no, ui.qr_url, ui.name AS u_name, ui.phone, ui.gender, ui.qt_status,
            b.branch AS branch
        FROM user__infos ui
        LEFT JOIN branches b ON ui.branch = b.id
        WHERE ui.reg_no not in (select reg_no from event__user__lists where event_id =  %s)
    """

    params = [selected_event_id]
    print("DEBUG --- Event---:", selected_event_id)  
    
    # ✅ Add search condition if needed
    if all_search:
        base_sql += " AND (ui.reg_no LIKE %s OR ui.name LIKE %s OR ui.phone LIKE %s OR b.branch LIKE %s)"
        params.extend([f'%{all_search}%', f'%{all_search}%', f'%{all_search}%', f'%{all_search}%'])

    print("DEBUG --- all_search:", all_search)
    print("DEBUG SQL:", base_sql)
    print("DEBUG PARAMS:", params)


    # ✅ Add order and pagination
    base_sql += " ORDER BY ui.sl ASC OFFSET %s ROWS FETCH NEXT %s ROWS ONLY"
    params.extend([offset, limit])

    # ✅ Execute query
    cursor.execute(base_sql, params)
    event_participant_list_all = dictfetchall(cursor)

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({
            "data": event_participant_list_all,
            "count": len(event_participant_list_all),            
        })
    
    # ✅ Otherwise → render HTML page
    return render(request, "healing/event_participant_list.html", {
        "event_participant_list_all": event_participant_list_all,
    })

def event_participant_list_for_left(request):
    # Get page & limit from request (default: 0–30)
    offset = int(request.GET.get('offset', 0))
    limit = int(request.GET.get('limit', 30))
   
    selected_event_id = request.GET.get("event", "").strip()
    
    cursor = connection.cursor()

    # ✅ Build base SQL query
    base_sql = """
        SELECT 
            ui.sl, ui.reg_no, ui.qr_url, ui.name AS u_name, ui.phone, ui.gender, ui.qt_status,
            b.branch AS branch
        FROM user__infos ui
        LEFT JOIN branches b ON ui.branch = b.id
        WHERE ui.reg_no in (select reg_no from event__user__lists where event_id =  %s)
    """
    params = [selected_event_id]
    print("DEBUG --- Event---for----left:", selected_event_id)  
    
    # ✅ Add order and pagination
    base_sql += " ORDER BY ui.sl ASC OFFSET %s ROWS FETCH NEXT %s ROWS ONLY"
    params.extend([offset, limit])

    # ✅ Execute query
    cursor.execute(base_sql, params)
    event_participant_list_for_left = dictfetchall(cursor)

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({
            "data_left": event_participant_list_for_left,
            "count": len(event_participant_list_for_left),            
        })
    
    # # ✅ Otherwise → render HTML page
    # return render(request, "healing/event_participant_list.html", {
    #     "event_participant_list_for_left": event_participant_list_for_left,
    # })
# views.py
def attendance_list(request):
    rows = int(request.GET.get("rows", 15))
    page = request.GET.get("page", 1)

    qs = Attendences.objects.select_related("event","reg_no").order_by("-id")
    paginator = Paginator(qs, rows)
    attendances = paginator.get_page(page)

    events = Events.objects.filter(status=1)
    users = UserInfos.objects.filter(status="Active")

    return render(request, "healing/attendance_list_.html", {
        "attendances": attendances,
        "events": events,
        "users": users,
        "rows_per_page": rows
    })

def get_attendance(request, id):
    att = get_object_or_404(Attendences, id=id)
    return JsonResponse({
        "id": att.id,
        "event": att.event.id,
        "reg_no": att.reg_no.id,
        "date": str(att.date)
    })




def attendance_add(request):
    if request.method=="POST":
        event_id = request.POST["event"]
        date = request.POST["date"]
        reg_no = request.POST["reg_no"]

        if Attendences.objects.filter(event_id=event_id,date=date,reg_no_id=reg_no).exists():
            return JsonResponse({"status":"exists","message":"Already marked!"})

        Attendences.objects.create(
            event_id=event_id,
            date=date,
            reg_no_id=reg_no,
            added_at=timezone.now()
        )

        rows = int(request.GET.get("rows",15))
        last_page = Paginator(Attendences.objects.all(),rows).num_pages
        return JsonResponse({"status":"success","message":"Attendance added","redirect_page":last_page})
def update_attendance(request):
    if request.method == "POST":
        att_id = request.POST.get("id")
        att = get_object_or_404(Attendences, id=att_id)
        att.event_id = request.POST.get("event_id")
        att.reg_no_id = request.POST.get("reg_no")
        att.date = request.POST.get("date")
        att.save()
        return JsonResponse({"status": "success", "message": "Updated successfully!!"})


def delete_attendance(request, id):
    att = get_object_or_404(Attendences, id=id)
    att.delete()
    return JsonResponse({"status": "success"})
def attendance_new(request):
    print("🎯 AJAX HIT:", request.GET)
    cursor = connection.cursor()
    cursor.execute("""
        SELECT 
            a.reg_no,
            a.event_id,
            a.date
            FROM attendences a
        """)
    attendance_check_list = dictfetchall(cursor)
    # attendance_check = Attendences.objects.all().order_by("event_id")
    # attendance_check_list = list(attendance_check.values("event_id", "reg_no", "date","qr_url"))

    selected_event_id = request.GET.get("event", "").strip()
    q = str(request.GET.get("std_qr_regno2", "").strip())

    # ✅ Safety check
    if not selected_event_id or not selected_event_id.isdigit():
        return render(request, "healing/attendance_new.html", {
            "event_tag_list": [],
            "selected_event_id": "",
            "q": q,
        })
    
    print("DEBUG --- Event:", selected_event_id) 
    print("QT / REG NO:", q) 

    #----------------------------------------------------------------
    # get_event = Events.objects.filter(id=selected_event_id).first()
    cursor = connection.cursor()
    cursor.execute("""
        SELECT 
            e.id,
            e.name,
            e.`all` AS allow_all
            FROM events e
            WHERE e.id = %s                   
        """,[selected_event_id])
    get_event = dictfetchall(cursor)
    #----------------------------------------------------------------
    event = get_event[0] if get_event else None

    if event and event['allow_all'] == 1:
    # if get_event and get_event.allow_all == 1:
        cursor = connection.cursor()
        cursor.execute("""
            SELECT 
            ui.sl, ui.reg_no, ui.qr_url, ui.name as u_name, ui.phone, ui.gender, ui.qt_status,             
            b.branch 
            FROM user__infos ui
            LEFT JOIN branches b ON ui.branch = b.id            
            WHERE (CAST(ui.reg_no AS CHAR) = %s OR ui.qr_url = %s)
            """, [q, q])
        event_tag_list = dictfetchall(cursor)        
        # WHERE (%s = '' OR CAST(ui.reg_no AS CHAR) = %s OR ui.qr_url = %s)
    else:
        cursor = connection.cursor()
        cursor.execute("""
            SELECT 
            eul.id, eul.event_id, eul.reg_no, e.name as event_name,
            ui.sl, ui.qr_url, ui.name as u_name, ui.phone, ui.gender, ui.qt_status, 
            b.branch 
            FROM event__user__lists eul 
            LEFT JOIN events e ON eul.event_id = e.id 
            LEFT JOIN user__infos ui ON eul.reg_no = ui.reg_no 
            LEFT JOIN branches b ON ui.branch = b.id 
            WHERE eul.event_id = %s
            AND (CAST(eul.reg_no AS CHAR) = %s OR ui.qr_url = %s)                    
            """, [selected_event_id, q, q])
            # AND (%s = '' OR CAST(eul.reg_no AS CHAR) = %s OR ui.qr_url = %s) 
        event_tag_list = dictfetchall(cursor)  

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({
            "event_tag_list": event_tag_list,
            "attendance_check_list": attendance_check_list,
            "get_event": event,
            # "selected_event_id": selected_event_id,
            # "q": q,
        })

    return render(request, "healing/attendance_new.html", {
        "event_tag_list": event_tag_list,
        "attendance_check_list": attendance_check_list,  
        # "q": q,
    })

def save_attendance(request):
    if request.method == "POST":
        event_id = request.POST.get('event_id')
        reg_no = request.POST.get('reg_no')
        date = request.POST.get('date')

        try:
            # Check for duplicates
            exists = Attendences.objects.filter(
                event_id=event_id,
                reg_no_id=reg_no,
                date=date
            ).exists()

            if exists:
                return JsonResponse({"status": "exists", "message": "Attendance already exists."})

            # Save new record
            Attendences.objects.create(
                event_id=event_id,
                reg_no_id=reg_no,
                date=date
            )
            return JsonResponse({"status": "success", "message": "Attendance saved successfully!!"})
        except Exception as e:
            return JsonResponse({"status": "error", "message": str(e)})

    return JsonResponse({"status": "failed", "message": "Invalid request"})

def save_attendance_temp(request):
    if request.method == "POST":
        event_id = request.POST.get('event_id')
        qr_url = request.POST.get('qr_url')
        date = request.POST.get('date')

        print("DEBUG --- all_search:", event_id)
        print("DEBUG SQL:", qr_url)
        print("DEBUG PARAMS:", date)

        try:
            # Check for duplicates
            exists = AttendenceTemps.objects.filter(
                event_id=event_id,
                qr_url=qr_url,
                date=date
            ).exists()

            if exists:
                return JsonResponse({"status": "exists", "message": "Attendance already in TEMP table."})

            # Save new record
            AttendenceTemps.objects.create(
                event_id=event_id,
                qr_url=qr_url,
                date=date
            )
            return JsonResponse({"status": "success", "message": "Attendance saved successfully in TEMP table!!"})
        except Exception as e:
            return JsonResponse({"status": "error", "message": str(e)})

    return JsonResponse({"status": "failed", "message": "Invalid request"})

def attendance_count(request):
    if request.method == "POST":
        event_id = request.POST.get('event_id')
        attendance_date = request.POST.get('date')

        cursor = connection.cursor()
        cursor.execute("""
            SELECT a.event_id,a.date,ui.gender,ui.qt_status,count(a.reg_no) as reg_count 
            FROM attendences a 
            LEFT JOIN user__infos ui ON a.reg_no = ui.reg_no
            WHERE a.event_id = %s AND a.date = %s
            GROUP BY a.event_id,a.date,ui.gender,ui.qt_status        
            """, [event_id, attendance_date])
        attendance_count_list = dictfetchall(cursor)

        cursor = connection.cursor()
        cursor.execute("""
            SELECT count(qr_url) as other_count 
            FROM attendence__temps            
            WHERE event_id = %s AND date = %s
            """, [event_id, attendance_date])
        attendance_other_count_list = dictfetchall(cursor)

        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({
                "attendance_count_list": attendance_count_list,
                "attendance_other_count_list": attendance_other_count_list,
            })

    # If not POST or not AJAX:
    return JsonResponse({"attendance_count_list": []})


def init_attendance_from_temp(request):
    event_id = request.GET.get('event')
    attendance_date = request.GET.get('att_date')

    cursor = connection.cursor()
    cursor.execute("""
        SELECT qr_url
        FROM attendence__temps
        WHERE event_id = %s AND date = %s             
        """, [event_id, attendance_date])
    attendance_temp_list = dictfetchall(cursor)

    events = Events.objects.all().order_by("name")   

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({
            "data_left": attendance_temp_list,
        }) 
    
    return render(request, "healing/attendance_temp.html", {
        "events": events,
    })

def init_attendance_from_signature(request):
    events = Events.objects.all().order_by("name")    
    return render(request, "healing/attendance_signature.html", {
        "events": events,
    })

def init_attendance_list(request):
    selected_event_id = request.GET.get("event", "").strip()
    events = Events.objects.all().order_by("name")  

    print("DEBUG --- Event:", selected_event_id) 

    if selected_event_id.isdigit():
        # event_tag_list = EventUserLists.objects.filter(event_id=int(selected_event_id)).order_by("reg_no")
        # event_tag_list = EventUserLists.objects.filter(event=selected_event_id).order_by('reg_no')

        cursor = connection.cursor()
        cursor.execute("""
            SELECT e.event_id, e.`date` as attn_date, e.status
            FROM event__schedules e
            WHERE e.event_id = %s 
            ORDER BY e.`date` ASC
        """, [selected_event_id])
        attendance_date_list = dictfetchall(cursor)         
        print("ok")
    else:
    #     attendance_date_list = []
        # attendance_date_list = EventUserLists.objects.none()
        print("none")
 
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({
                "attendance_date_list": attendance_date_list, 
            })
    
    return render(request, "healing/attendance_list.html", {
        "events": events,               
    })

def attendance(request):
    events = Events.objects.all().order_by("name") 

    return render(request, "healing/attendance.html", {
        "events": events,
    })

def load_event_tag(request):
    selected_event_id = request.GET.get("event", "").strip()
    # selected_event_id = request.GET['event']   
    print("DEBUG --- Event:", selected_event_id)  
    # event_tag_list = EventUserLists.objects.filter(event=selected_event_id).order_by('reg_no')
    if selected_event_id.isdigit():
        # event_tag_list = EventUserLists.objects.filter(event_id=int(selected_event_id)).order_by("reg_no")
        # event_tag_list = EventUserLists.objects.filter(event=selected_event_id).order_by('reg_no')

        cursor = connection.cursor()
        cursor.execute("""
            SELECT e.*
            FROM event__user__lists e
            WHERE e.event_id = %s 
        """, [selected_event_id])
        event_tag_list = dictfetchall(cursor)         
        print("ok")
    else:
        event_tag_list = EventUserLists.objects.none()
        print("none")
    return render(request, "healing/event_tag_list.html", {"event_tag_list":event_tag_list})

def attendance_old(request):
    selected_event_id = request.GET.get("event", "").strip()
    q = request.GET.get("std_qr_regno2", "").strip()
    # selected_event_id = request.GET.get("event").strip()
    # q = request.GET.get("std_qr_regno2").strip()

    # print("DEBUG --- Event:", selected_event_id)    

    # print("DEBUG --- Query:", q)
    # print("DEBUG --- GET params:", request.GET.dict())
    events = Events.objects.all().order_by("name")

    qs = EventUserLists.objects.select_related("event", "reg_no__branch")
   
    # eventid = get_object_or_404(Events, id=int(selected_event_id))
    # if selected_event_id.isdigit():
    #     eventid = Events.objects.filter(id=int(selected_event_id)).first()
    # else:
    #     eventid = Events.objects.order_by("id").first()  # fallback
    # if not eventid:
    #     return HttpResponse("No events in the database.")
    
    # if eventid.all == 1:   # integer check
    #     qs = UserInfos.objects.all().order_by("name")
    # else:
    #     qs = EventUserLists.objects.select_related("event", "reg_no__branch")

    # print("QS SQL:", qs.query)
    # print("QS Data:", list(qs.values("event", "reg_no__reg_no", "reg_no__qr_url")[:5]))

    if selected_event_id.isdigit():
        qs = qs.filter(event_id=selected_event_id)

    if q:
        qs = qs.filter(
        Q(reg_no__qr_url__iexact=q) |
        Q(reg_no__reg_no__iexact=q)
        )

    
    # if selected_event_id.isdigit() and q:
    #     # ✅ Both event and QR/reg_no provided
    #     qs = qs.filter(
    #             Q(event_id=int(selected_event_id)) &
    #             (Q(reg_no__qr_url__iexact=q) | Q(reg_no__reg_no__iexact=q))
    #         )
    #     print(str(qs.query))
    #     return HttpResponse(str(qs.query))
    
    # if qs.all == 1:   # integer check
    #     print(events.name)
    #     # return HttpResponseBadRequest("Invalid or missing event id")
    #     return HttpResponse("Check your console for printed events")
    
    # print("DEBUG --- Event:", selected_event_id)   
    # print("DEBUG --- Query:", q)
    # print("QS SQL:", qs.query)
    # print("QS Data:", list(qs.values("event_id", "reg_no__reg_no", "reg_no__qr_url")[:5]))


    # if selected_event_id.isdigit():
    #     # ✅ Only event filter
    #     qs = qs.filter(event_id=selected_event_id)
    # elif q:
    #     # ✅ Only QR/Reg filter
    #     qs = qs.filter(
    #     Q(reg_no__qr_url__iexact=q) |
    #     Q(reg_no__reg_no__iexact=q)
    #     )

    # 🔑 Flatten queryset into dicts
    # staff_list = qs.values(
    #     "id",
    #     "event_id",
    #     "event__name",
    #     "reg_no__sl",
    #     "reg_no__name",
    #     "reg_no__reg_no",
    #     "reg_no__phone",
    #     "reg_no__branch__branch",
    # )

    staff_list = qs.values(
        "event_id",
        "reg_no",  # FK id (you can keep it)
        reg_no_str=F("reg_no__reg_no"),   # <-- add this line
        event_name=F("event__name"),
        sl=F("reg_no__sl"),
        name=F("reg_no__name"),
        phone=F("reg_no__phone"),
        gender=F("reg_no__gender"),
        qt_status=F("reg_no__qt_status"),
        branch_id=F("reg_no__branch_id"),
        branch_name=F("reg_no__branch__branch"),
    )

    if staff_list:
        s = staff_list[0]  # first record
        # user_reg_no = s["reg_no"]  # this is the FK id
        event_id = s["event_id"]
        user_instance = UserInfos.objects.get(reg_no=s["reg_no"])  # get UserInfos instance

        # ✅ Save attendance
        _, created = Attendences.objects.get_or_create(
        # Attendences.objects.get_or_create(
            event_id=event_id,
            reg_no=user_instance,
            date=timezone.now().date()
        )

        if created:
            message = "Attendance Successful!"
        else:
            message = "Already exists!"

    if request.headers.get("x-requested-with") == "XMLHttpRequest":
        if staff_list:
            s = staff_list[0]
            return JsonResponse({
                "found": True,
                "id": s["sl"],
                "name": s["name"],
                "reg_no": s["reg_no_str"],   # <-- use the new alias
                "phone": s["phone"],
                "branch_name": s["branch_name"],
                "message": message,   # <-- send the message to JS
            })
        else:
            return JsonResponse({
                "found": False,
                "message": "Participant Not In List!"
            })        

    # # For normal render
    
    return render(request, "healing/attendance.html", {
        "staff": staff_list,
        "events": events,
        "selected_event_id": selected_event_id,
    })

# def attendance(request):
#     selected_event_id = request.GET.get("event", "").strip()
#     q = request.GET.get("std_qr_regno2", "").strip()

#     print("DEBUG --- Event:", selected_event_id)
#     print("DEBUG --- Query:", q)

#     qs = EventUserLists.objects.select_related("event", "reg_no__branch")
    
#     # if selected_event_id.isdigit():
#     #     qs = qs.filter(event_id=selected_event_id)

#     # if q:
#     #     qs = qs.filter(Q(reg_no__qr_url=q) | Q(reg_no__reg_no=q))

#     # if selected_event_id.isdigit() and q:
#     #     # ✅ Both event and QR/reg_no provided
#     #     qs = qs.filter(
#     #             Q(event_id=int(selected_event_id)) &
#     #             (Q(reg_no__qr_url__iexact=q) | Q(reg_no__reg_no__iexact=q))
#     #         )

#     if selected_event_id.isdigit():
#         # ✅ Only event filter
#         qs = qs.filter(event_id=selected_event_id)
#     elif q:
#         # ✅ Only QR/Reg filter
#         qs = qs.filter(Q(reg_no__qr_url=q) | Q(reg_no__reg_no=q))

#     # 🔑 Flatten queryset into dicts
#     staff_list = qs.values(
#         "id",
#         "event_id",
#         "event__name",
#         "reg_no__sl",
#         "reg_no__name",
#         "reg_no__reg_no",
#         "reg_no__phone",
#         "reg_no__branch__branch",
#     )

#     if request.headers.get("x-requested-with") == "XMLHttpRequest":
#         if staff_list:
#             s = staff_list[0]
#             return JsonResponse({
#                 "found": True,
#                 "id": s["reg_no__sl"],
#                 "name": s["reg_no__name"],
#                 "reg_no": s["reg_no__reg_no"],
#                 "phone": s["reg_no__phone"],
#                 "branch_name": s["reg_no__branch__branch"],
#             })
#         else:
#             return JsonResponse({"found": False})

#     # For normal render
#     events = Events.objects.all().order_by("name")
#     return render(request, "healing/attendance.html", {
#         "staff": staff_list,
#         "events": events,
#         "selected_event_id": selected_event_id,
#     })
   

def branches(request):

    
    return render(request,"healing/branches.html")


def std_search(request):
    qr_regno = request.GET.get("std_qr_regno1", "").strip()

    if qr_regno:
        staff = (UserInfos.objects
                 .select_related('branch')
                 .filter(
                     Q(qr_url__icontains=qr_regno) |
                     Q(reg_no__icontains=qr_regno)
                 )
                 .values(
                        'id', 'sl', 'name', 'reg_no', 'phone', 'gender', 'image',
                        # 'id', 'sl', 'name', 'reg_no', 'phone', 'gender', 'sl',
                        branch_name=F('branch__branch')
                    ))
    else:
        staff = None

    if request.headers.get("x-requested-with") == "XMLHttpRequest":
        if staff:
            return JsonResponse({
                "status": "ok",
                "data": list(staff),   # convert queryset → list
                "MEDIA_URL": settings.MEDIA_URL,
            })
        else:
            return JsonResponse({"status": "not_found"})

    return render(request, "healing/std_search.html",{"staff":staff})

def std_show(request):
    qr_regno2 = request.GET.get("std_qr_regno2", "").strip()
       
    staff_qs = (
        UserInfos.objects
        .select_related("branch")
        .filter(Q(qr_url=qr_regno2) | Q(reg_no=qr_regno2))
        .values(
            "id", "sl", "name", "reg_no", "phone", "gender", "image",
            branch_name=F("branch__branch")
        )
    )

    staff_list = list(staff_qs)  # convert to list

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        if staff_list:
            s = staff_list[0]
            return JsonResponse({
                "found": True,
                "id": s['sl'],
                "reg_no": s['reg_no'],
                "name": s['name'],
                "phone": s['phone'],
                "branch_name": s['branch_name'],
                "sl": s['sl'],
            })
        else:
            return JsonResponse({"found": False})

    return render(request, "healing/std_show.html", {"staff": staff_list})


def tag_with_event(request):
    selected_event_id = request.GET.get("event", "").strip()
    q = request.GET.get("q", "").strip()

    events = Events.objects.all().order_by("name")

    # Start from full queryset with relations
    qs = EventUserLists.objects.select_related("event", "reg_no__branch")

    # ✅ Only filter if event selected
    if selected_event_id.isdigit():
        qs = qs.filter(event_id=selected_event_id)

    # ✅ Apply search if q provided
    if q:
        qs = qs.filter(
        Q(reg_no__qr_url__iexact=q) |
        Q(reg_no__reg_no__iexact=q)
)

        # qs = qs.filter(Q(reg_no__qr_url=q) | Q(reg_no__reg_no=q))

        # qs = qs.filter(
        #     Q(reg_no__name__icontains=q) |
        #     Q(reg_no__phone__icontains=q) |
        #     Q(reg_no__gender__icontains=q) |
        #     Q(reg_no__qt_status__icontains=q) |
        #     Q(reg_no__branch__branch__icontains=q) |
        #     Q(reg_no__reg_no__icontains=q)
        # )

    # ✅ Then flatten into values for template
    tag_event_user_list = qs.values(
        "event_id",
        "reg_no",  # EventUserLists FK value
        event_name=F("event__name"),
        sl=F("reg_no__sl"),
        name=F("reg_no__name"),
        phone=F("reg_no__phone"),
        gender=F("reg_no__gender"),
        qt_status=F("reg_no__qt_status"),
        branch_id=F("reg_no__branch_id"),
        branch_name=F("reg_no__branch__branch"),
    )

    # ✅ Pagination
    paginator = Paginator(tag_event_user_list, 10)
    page_number = request.GET.get("page", 1)
    page_obj = paginator.get_page(page_number)

    return render(
        request,
        "healing/tag_with_event.html",
        {
            "events": events,
            "selected_event_id": selected_event_id,
            "tag_event_user_list": page_obj,
        }
    )
    
def attendance_report(request):
    event_id = request.GET.get('event_id')
    date_str = request.GET.get('date')

    context = {
        'attendance_list': [],
        'selected_date': date_str or '---',
        'event_name': '---',
    }

    if not event_id or not date_str:
        return render(request, 'healing/attendance_report.html', context)

    # Parse date
    try:
        selected_date = datetime.strptime(date_str, '%Y-%m-%d').date()
    except ValueError:
        context['selected_date'] = 'Invalid Date'
        return render(request, 'healing/attendance_report.html', context)
    context['selected_date'] = selected_date

    event = get_object_or_404(Events, id=int(event_id))
    context['event_name'] = event.name

    # Use select_related for efficiency
    attendance_qs = Attendences.objects.filter(
        event_id=event.id, date=selected_date
    ).select_related('reg_no', 'reg_no__branch')

    final_list = []

    for a in attendance_qs:
        user = a.reg_no  # UserInfos object

        # Generate barcode from reg_no
        barcode_img = None
        reg_no_value = user.reg_no

        try:
            image = treepoem.generate_barcode(
                barcode_type='code128',
                data=str(reg_no_value)
            )
            image = image.convert('1')
            image = image.resize((150, 60), Image.LANCZOS)
            buffer = BytesIO()
            image.save(buffer, format='PNG')
            buffer.seek(0)
            barcode_img = "data:image/png;base64," + base64.b64encode(buffer.read()).decode()
        except Exception as e:
            print(f"Barcode generation failed for {reg_no_value}: {e}")

        final_list.append({
            'sl': a.id,
            'reg_no': reg_no_value,
            'name': getattr(user, 'name', '---'),
            'gender': getattr(user, 'gender', '---'),
            'branch': getattr(getattr(user, 'branch', None), 'branch', '---'),
            'status': getattr(user, 'qt_status', '---'),
            'barcode_img': barcode_img,
            'barcode_text': reg_no_value,
        })

    context['attendance_list'] = final_list
    return render(request, 'healing/attendance_report.html', context)
