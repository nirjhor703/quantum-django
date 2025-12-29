from django.db import connection
from django.shortcuts import render

def dictfetchall(cursor):
    columns = [col[0] for col in cursor.description]
    return [
        dict(zip(columns, row))
        for row in cursor.fetchall()
    ]

def home(request):
    page = int(request.GET.get("page", 1))
    per_page = 10
    offset = (page - 1) * per_page

    cursor = connection.cursor()

    # staff list
    cursor.execute("""
        SELECT S.*, B.branch as branch_name
        FROM user__infos S
        JOIN branches B ON S.branch = B.id
        ORDER BY S.sl ASC
        OFFSET %s ROWS FETCH NEXT %s ROWS ONLY
    """, [offset, per_page])
    staff = dictfetchall(cursor)

    # attendance counts
    cursor.execute("""
        SELECT gender, qt_status, COUNT(*) as cnt
        FROM user__infos
        GROUP BY gender, qt_status
    """)
    counts = dictfetchall(cursor)

    # # default counts
    # male_grad = male_pro = female_grad = female_pro = other = 0

    # for row in counts:
    #     g, q, c = row["gender"], row["qt_status"], row["cnt"]
    #     if g == "Male" and q == "Graduate":
    #         male_grad = c
    #     elif g == "Male" and q == "Pro-master":
    #         male_pro = c
    #     elif g == "Female" and q == "Graduate":
    #         female_grad = c
    #     elif g == "Female" and q == "Pro-master":
    #         female_pro = c
    #     else:
    #         other += c

    context = {
        "staff": staff,
        "page": page,
        "per_page": per_page,
        "total_pages": 10,  # you can calculate total pages with COUNT(*)
        "male_grad": male_grad,
        "male_pro": male_pro,
        "female_grad": female_grad,
        "female_pro": female_pro,
        "tot_male": male_grad + male_pro,
        "tot_female": female_grad + female_pro,
        "other": other,
        "tot": male_grad + male_pro + female_grad + female_pro + other,
    }

    return render(request, "home.html", context)
