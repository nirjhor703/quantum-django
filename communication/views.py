from django.shortcuts import render
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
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
from accounts.decorators import login_required_session
from PIL.Image import LANCZOS


os.environ["PATH"] += os.pathsep + r"C:\Program Files\gs\gs10.06.0\bin"
os.environ["GS_PROG"] = r"C:\Program Files\gs\gs10.06.0\bin\gswin64c.exe"


@csrf_exempt

def dictfetchall(cursor):
    """Return all rows from a cursor as a list of dicts."""
    columns = [col[0] for col in cursor.description]
    return [
        dict(zip(columns, row))
        for row in cursor.fetchall()
    ]

def communicator_list(request):
    selected_branch_id = request.GET.get("branch", "").strip()
    # all_search_left = request.GET.get('all_search_left', '').strip()
    # all_search_right = request.GET.get('all_search_right', '').strip()
    # offset = int(request.GET.get("offset", 0))
    # limit = int(request.GET.get("limit", 20))

    # print("DEBUG --- Event:", selected_event_id)
    # print("DEBUG --- all_search_right:", all_search_right) 
    # print("DEBUG --- all_search_left:", all_search_left) 
   
   
    # ✅ Otherwise → render HTML page
    return render(request, "communication/communicator.html", {
        "selected_branch_id": selected_branch_id,
    })


def load_table_right(request):
    all_search_right = request.GET.get('all_search_right', '').strip()
    offset = int(request.GET.get("offset", 0))
    limit = int(request.GET.get("limit", 20))

    print("DEBUG --- all_search_right:", all_search_right)
  
    cursor = connection.cursor()
    base_sql = """
        SELECT 
            ui.sl, ui.reg_no, ui.qr_url, ui.name AS u_name, ui.phone, ui.gender, ui.qt_status,
            b.branch AS branch
        FROM user__infos ui
        LEFT JOIN branches b ON ui.branch = b.id
        WHERE ui.reg_no not in (select reg_no from communicators)
    """
    params = []
    
    # ✅ Add search condition if needed
    if all_search_right:
        base_sql += " AND (ui.reg_no LIKE %s OR ui.name LIKE %s OR ui.phone LIKE %s OR b.branch LIKE %s)"
        params.extend([f'%{all_search_right}%', f'%{all_search_right}%', f'%{all_search_right}%', f'%{all_search_right}%'])

    # ✅ Add order and pagination
    base_sql += " ORDER BY ui.sl ASC OFFSET %s ROWS FETCH NEXT %s ROWS ONLY"
    params.extend([offset, limit])

    # ✅ Execute query
    cursor.execute(base_sql, params)
    load_data_all = dictfetchall(cursor)

    ############################################################

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({
            "data_all": load_data_all,
            "count": len(load_data_all),
        })
    
def search_participant_right(request):
    all_search_right = request.GET.get('all_search_right', '').strip()
    offset = int(request.GET.get("offset", 0))
    limit = int(request.GET.get("limit", 20))

    print("DEBUG --- all_search_right...................:", all_search_right)
  
    cursor = connection.cursor()
    base_sql = """
        SELECT 
            ui.sl, ui.reg_no, ui.qr_url, ui.name AS u_name, ui.phone, ui.gender, ui.qt_status,
            b.branch AS branch
        FROM user__infos ui
        LEFT JOIN branches b ON ui.branch = b.id
        WHERE ui.reg_no not in (select reg_no from communicators)
    """
    params = []
    
    # ✅ Add search condition if needed
    if all_search_right:
        base_sql += " AND (ui.reg_no LIKE %s OR ui.name LIKE %s OR ui.phone LIKE %s OR b.branch LIKE %s)"
        params.extend([f'%{all_search_right}%', f'%{all_search_right}%', f'%{all_search_right}%', f'%{all_search_right}%'])

    # ✅ Add order and pagination
    base_sql += " ORDER BY ui.sl ASC OFFSET %s ROWS FETCH NEXT %s ROWS ONLY"
    params.extend([offset, limit])

    # ✅ Execute query
    cursor.execute(base_sql, params)
    load_data_all = dictfetchall(cursor)

    ############################################################

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({
            "data_all": load_data_all,
            "count": len(load_data_all),
        })
    
def search_communication_list_right(request):
    communicator = request.GET.get('reg_no', '').strip()
    all_search_right = request.GET.get('all_search_right', '').strip()
    offset = int(request.GET.get("offset", 0))
    limit = int(request.GET.get("limit", 20))

    print("DEBUG --- reg_no...................:", communicator)
    print("DEBUG --- all_search_right...................:", all_search_right)
  
    cursor = connection.cursor()
    base_sql = """
        SELECT 
            ui.sl, ui.reg_no, ui.qr_url, ui.name AS u_name, ui.phone, ui.gender, ui.qt_status,
            b.branch AS branch
        FROM user__infos ui
        LEFT JOIN branches b ON ui.branch = b.id
        WHERE ui.reg_no in (select communication_reg_no from communicators_communication_lists
        WHERE communicator_reg_no = %s)

    """
    params = [communicator]
    
    # ✅ Add search condition if needed
    if all_search_right:
        base_sql += " AND (ui.reg_no LIKE %s OR ui.name LIKE %s OR ui.phone LIKE %s OR b.branch LIKE %s)"
        params.extend([f'%{all_search_right}%', f'%{all_search_right}%', f'%{all_search_right}%', f'%{all_search_right}%'])

    # ✅ Add order and pagination
    base_sql += " ORDER BY ui.sl ASC OFFSET %s ROWS FETCH NEXT %s ROWS ONLY"
    params.extend([offset, limit])

    # ✅ Execute query
    cursor.execute(base_sql, params)
    load_data_all = dictfetchall(cursor)

    ############################################################

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({
            "data_all": load_data_all,
            "count": len(load_data_all),
        })
    
def load_table_left(request):
    # selected_branch_id = request.GET.get("branch", "").strip()
    all_search_left = request.GET.get('all_search_left', '').strip()
    offset = int(request.GET.get("offset", 0))
    limit = int(request.GET.get("limit", 20))

    print("DEBUG --- all_search_left:", all_search_left)
  
    cursor = connection.cursor()
    base_sql = """
        SELECT 
            ui.sl, ui.reg_no, ui.qr_url, ui.name AS u_name, ui.phone, ui.gender, ui.qt_status,
            b.branch AS branch
        FROM user__infos ui
        LEFT JOIN branches b ON ui.branch = b.id
        WHERE ui.reg_no in (select reg_no from communicators)
        
    """
    params = []
    # AND ui.branch = %s
    # ✅ Add search condition if needed
    if all_search_left:
        base_sql += " AND (ui.reg_no LIKE %s OR ui.name LIKE %s OR ui.phone LIKE %s OR b.branch LIKE %s)"
        params.extend([f'%{all_search_left}%', f'%{all_search_left}%', f'%{all_search_left}%', f'%{all_search_left}%'])

    # ✅ Add order and pagination
    base_sql += " ORDER BY ui.sl ASC OFFSET %s ROWS FETCH NEXT %s ROWS ONLY"
    params.extend([offset, limit])

    # ✅ Execute query
    cursor.execute(base_sql, params)
    data_left = dictfetchall(cursor)

    ############################################################

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({
            "data_left": data_left,
            "count": len(data_left),
        })
    

def communicator_add(request):
    added_at = timezone.now()
    if request.method == 'POST':
        regno = request.POST.get('regno')

        print("DEBUG --- regno>>>>:", regno)

        try:
            # Check for duplicates
            cursor = connection.cursor()
            base_sql = """
                SELECT reg_no
                FROM communicators
                WHERE reg_no = %s
            """
            params = [regno]

            # ✅ Execute query
            cursor.execute(base_sql, params)
            search_regno = dictfetchall(cursor)

            if len(search_regno) == 0:
                # print("DEBUG --- exists") 
                #----------------------------------------------------------------
                # UPDATE
                cursor = connection.cursor()
                base_sql = """
                    INSERT INTO communicators 
                    (reg_no, added_by, added_at, status) 
                    VALUES (%s, '', %s, '1')
                """
                params = [regno, added_at]

                # ✅ Execute query
                cursor.execute(base_sql, params)
                
                return JsonResponse({"status": "success", "message": f"✅ Participant added successfully as communicator.\nREG-NO - {regno}"})
            else:
                return JsonResponse({"status": "found", "message": "Already Exists."})


        except Exception as e:
            return JsonResponse({"status": "error", "message": str(e)})
        
def save_communication_feedback(request):
    added_at = timezone.now()
    if request.method == 'POST':   
        feedback_id = request.POST.get('feedback_id')
        # feedbacktype = request.POST.get('feedbacktype', '').strip()
        communicator_regno = request.POST.get('communicator_regno')
        communication_regno = request.POST.get('communication_regno')
        comment_feedback = request.POST.get('comment_feedback', '').strip()

        print("DEBUG --- feedbacktype>>>>:", feedback_id)
        print("DEBUG --- communicator_regno>>>>:", communicator_regno)
        print("DEBUG --- communication_regno>>>>:", communication_regno)
        print("DEBUG --- comment_feedback>>>>:", comment_feedback)

        # print("DEBUG --- exists") 
        #----------------------------------------------------------------
        # feedbacktype = request.POST.get('feedbacktype', '').strip()
        # communicator_regno = request.POST.get('communicator_regno')
        # communication_regno = request.POST.get('communication_regno')
        # comment_feedback = request.POST.get('comment_feedback', '').strip()

        # UPDATE
        cursor = connection.cursor()
        base_sql = """
            INSERT INTO communication_feedbacks 
            (communicator_reg_no, communication_reg_no, sl, communication_feedback_id, comment, added_at, status)
            VALUES (%s, %s, '1', %s, %s, %s, '1')
        """
        params = [communicator_regno, communication_regno, feedback_id, comment_feedback, added_at]

        # ✅ Execute query
        cursor.execute(base_sql, params)
        cursor.close()
        return JsonResponse({"status": "success", "message": f"✅ Participant added successfully as communicator.\nREG-NO - {communication_regno}"})
        
    # except Exception as e:
    #     return JsonResponse({"status": "error", "message": str(e)})


@csrf_exempt
def communicator_remove(request):
    reg_no = request.POST.get('reg_no')

    if not reg_no:
        return JsonResponse({'success': False, 'error': 'Missing reg_no'}, status=400)

    #----------------------------------
    cursor = connection.cursor()
    base_sql = """
        SELECT communicator_reg_no
        FROM communicators_communication_lists
        WHERE communicator_reg_no = %s
    """
    params = [reg_no]

    # ✅ Execute query
    cursor.execute(base_sql, params)
    search_communicator = dictfetchall(cursor)

    if len(search_communicator) > 0:
        return JsonResponse({'success': False, 'exists': '⚠️ Can not remove.\nThis Communicator has communication list\nRemove the communication list first then try again.'})
    #----------------------------------
    cursor = connection.cursor()
    base_sql = """
        DELETE FROM communicators WHERE reg_no = %s
    """
    params = [reg_no]
    cursor.execute(base_sql, params)
   
    return JsonResponse({'success': True})

@csrf_exempt
def communication_remove(request):
    reg_no = request.POST.get('reg_no')

    if not reg_no:
        return JsonResponse({'success': False, 'error': 'Missing reg_no'}, status=400)

    with connection.cursor() as cursor:
        cursor.execute(
            "DELETE FROM communicators_communication_lists WHERE communication_reg_no = %s",
            [reg_no]
        )

    return JsonResponse({'success': True})

@csrf_exempt
def communication_remove_feedback(request):
    feedback_existing_id = request.POST.get('feedback_existing_id')
    # communicator_regno = request.POST.get('communicator_regno')
    # communication_regno = request.POST.get('communication_regno')

    print("DEBUG --- feedback_existing_id:", feedback_existing_id)
    # print("DEBUG --- communicator_regno:", communicator_regno)
    # print("DEBUG --- communication_regno:", communication_regno)

    if not feedback_existing_id:
        return JsonResponse({'success': False, 'error': 'Missing feedback'}, status=400)

    cursor = connection.cursor()
    # base_sql = """
    #     DELETE FROM communication_feedbacks
    #     WHERE communicator_reg_no = %s
    #     AND communication_reg_no = %s
    #     AND communication_feedback_id = %s
    # """
    # params = [communicator_regno, communication_regno, feedback_existing_id]
    base_sql = """
        DELETE FROM communication_feedbacks
        WHERE id = %s
    """
    params = [feedback_existing_id]

    # ✅ Execute query
    cursor.execute(base_sql, params)
    # search_communicator = dictfetchall(cursor)

    return JsonResponse({'success': True})

def communicator_load_table_left(request):
    all_search_left = request.GET.get('all_search_left', '').strip()
    offset = int(request.GET.get("offset", 0))
    limit = int(request.GET.get("limit", 20))

    print("DEBUG --- all_search_left:", all_search_left)
  
    cursor = connection.cursor()
    base_sql = """
        SELECT 
            ui.sl, ui.reg_no, ui.qr_url, ui.name AS u_name, ui.phone, ui.gender, ui.qt_status,
            b.branch AS branch
        FROM user__infos ui
        LEFT JOIN branches b ON ui.branch = b.id
        WHERE ui.reg_no in (select reg_no from communicators)
    """
    params = []
    
    # ✅ Add search condition if needed
    if all_search_left:
        base_sql += " AND (ui.reg_no LIKE %s OR ui.name LIKE %s OR ui.phone LIKE %s OR b.branch LIKE %s)"
        params.extend([f'%{all_search_left}%', f'%{all_search_left}%', f'%{all_search_left}%', f'%{all_search_left}%'])

    # ✅ Add order and pagination
    base_sql += " ORDER BY ui.sl ASC OFFSET %s ROWS FETCH NEXT %s ROWS ONLY"
    params.extend([offset, limit])

    # ✅ Execute query
    cursor.execute(base_sql, params)
    data_left = dictfetchall(cursor)

    ############################################################

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({
            "data_left": data_left,
            "count": len(data_left),
        })
   
    return render(request, "communication/communication.html", {
        "data_left": data_left,
    })

def communication_list(request):
    return render(request, "communication/communication_list.html")


def save_communication_from_list(request):
    added_at = timezone.now()
    if request.method == 'POST':
        try:
            communicator_reg_no = request.POST.get("reg_no", "").strip()
            reg_list_json = request.POST.get('reg_list')

            if not communicator_reg_no:
                return JsonResponse({'status': 'error', 'message': '❌ Communicator Reg-No is missing'})
            
            reg_list = json.loads(reg_list_json) if reg_list_json else []

            today = timezone.now().date()
            inserted = 0
            skipped = 0
            not_found = 0  # For reg_no not in UserInfos
            skipped_communicator = 0  # For reg_no in communicators

            for reg_no in reg_list:
                # ✅ Check if reg_no exists in UserInfos table
                #================================================================
                cursor = connection.cursor()
                
                # ✅ Check if reg_no exists in UserInfos table
                base_sql = """
                    SELECT reg_no FROM user__infos WHERE reg_no = %s
                """
                params = [reg_no]

                cursor.execute(base_sql, params)
                search_regno_in_user_infos = dictfetchall(cursor)
                
                if len(search_regno_in_user_infos) == 0:
                    not_found += 1
                    continue
                
                # ✅ Check if reg_no exists in communicators table
                base_sql = """
                    SELECT reg_no FROM communicators WHERE reg_no = %s
                """
                params = [reg_no]

                cursor.execute(base_sql, params)
                search_regno_in_communicators = dictfetchall(cursor)
                
                if len(search_regno_in_communicators) > 0:
                    skipped_communicator += 1
                    continue                
                
                # ✅ Check if reg_no exists in communicators_communication_lists table
                base_sql = """
                    SELECT communication_reg_no
                    FROM communicators_communication_lists
                    WHERE communication_reg_no = %s
                """
                params = [reg_no]

                cursor.execute(base_sql, params)
                search_regno = dictfetchall(cursor)

                if len(search_regno) > 0:
                    skipped += 1                    
                    continue                
                
                # ✅ insert into table communicators_communication_lists
                base_sql = """
                    INSERT INTO communicators_communication_lists 
                    (communicator_reg_no, communication_reg_no, added_by, added_at, status) 
                    VALUES (%s, %s, '', %s, '1')
                """
                params = [communicator_reg_no, reg_no, added_at]

                cursor.execute(base_sql, params)
                inserted += 1

            return JsonResponse({
                'status': 'success',
                'message': (
                    f"✅ Inserted: {inserted} \n"
                    f"⏩ Skipped (already exists): {skipped} \n"
                    f"❌ Not found in UserInfos: {not_found} \n"
                    f"⚠️ Skipped Communicators: {skipped_communicator}"
                )
            })
            #======================================================================

        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)})

    return JsonResponse({'status': 'error', 'message': 'Invalid request method'})

def communication_load_feedback_type(request):
    offset = int(request.GET.get("offset", 0))
    limit = int(request.GET.get("limit", 20))

    cursor = connection.cursor()
    base_sql = """
        SELECT 
            f.id, f.feedback
        FROM communication_feedback_types f
    """
    params = []
    
    # ✅ Add order and pagination
    base_sql += " ORDER BY f.id ASC OFFSET %s ROWS FETCH NEXT %s ROWS ONLY"
    params.extend([offset, limit])

    # ✅ Execute query
    cursor.execute(base_sql, params)
    data_feedback_type = dictfetchall(cursor)

    ############################################################

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({
            "data_feedback_type": data_feedback_type,
        })
    
    
def get_communication_feedback_existing_list(request):
    reg_no = request.GET.get('reg_no')
    # offset = int(request.GET.get("offset", 0))
    # limit = int(request.GET.get("limit", 20))

    print("DEBUG --- regno>>>>:", reg_no)

    cursor = connection.cursor()
    base_sql = """
        SELECT 
            f.id,
            f.communicator_reg_no,
            f.communication_reg_no,
            f.added_at,
            f.sl,
            f.communication_feedback_id,
            t.feedback,
            f.comment
            FROM communication_feedbacks f
            LEFT JOIN communication_feedback_types t ON f.communication_feedback_id = t.id
            WHERE f.communication_reg_no = %s
	    ORDER BY f.id DESC
        """
    params = [reg_no]
    
    # # ✅ Add order and pagination
    # base_sql += " ORDER BY f.sl ASC OFFSET %s ROWS FETCH NEXT %s ROWS ONLY"
    # params.extend([offset, limit])

    # ✅ Execute query
    cursor.execute(base_sql, params)
    communication_feedback_existing_list = dictfetchall(cursor)

    ############################################################

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({
            "communication_feedback_existing_list": communication_feedback_existing_list,
        })
    

def communication_feedback_list(request):
    return render(request, "communication/communication_feedback_list.html")