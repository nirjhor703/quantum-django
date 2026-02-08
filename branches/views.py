from django.shortcuts import render
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET
from django.views.decorators.http import require_POST
import json
from django.http import JsonResponse, HttpResponse, HttpRequest
from django.db import connection
from django.db.models import F, Q
from django.db.models import Count, Case, When, IntegerField, Q
import treepoem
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

# def events_home(request):
#     """Render event list page with existing events"""
#     data = Events.objects.all().order_by('-id') 
#     return render(request, 'events/event_list.html', {'data': data})

@require_GET
def get_branches(request):

    cursor = connection.cursor()
    base_sql = """
        SELECT 
            b.id, b.branch
        FROM branches b
        ORDER BY b.branch
    """
    params = []
    
    # ✅ Execute query
    cursor.execute(base_sql, params)
    load_data_all = dictfetchall(cursor)

    return JsonResponse({'branches': load_data_all})