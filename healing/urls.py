
from django.http import HttpResponse
from . import views
from django.contrib import admin
from django.urls import path
from django.shortcuts import render

# def home(request):
#     return HttpResponse("quantum/dashboard/template")

urlpatterns = [
    path("std_add/",views.add, name="std_add"),
    path("std_edit/",views.edit, name="std_edit"),
    path("std_search/",views.std_search, name="std_search"),
    path("std_show/",views.std_show, name="std_show"),
    path("attendance/",views.attendance, name="attendance"),
    path("attendance_new/",views.attendance_new, name="attendance_new"),
    path("init_attendance_list/",views.init_attendance_list, name="init_attendance_list"),
    path("attendance-list-right/",views.attendance_list_right, name="attendance_list_right"),
    path("attendance-remove/",views.attendance_remove, name="attendance_remove"),
    path("init-attendance-from-temp/",views.init_attendance_from_temp, name="init_attendance_from_temp"),
    path("attendance-remove-from-temp/",views.attendance_remove_from_temp, name="attendance_remove_from_temp"),
    path("init-attendance-from-signature/",views.init_attendance_from_signature, name="init_attendance_from_signature"),
    path("save-attendance-from-signature/",views.save_attendance_from_signature, name="save_attendance_from_signature"),
    path("attendance-count/",views.attendance_count, name="attendance_count"),
    path("attendance-temp-update-form/",views.attendance_temp_update_form, name="attendance-temp-update-form"),
    # path("attendance-temp-update-form/<int:id>/",views.attendance_temp_update_form, name="attendance-temp-update-form"),
    path('save-attendance/', views.save_attendance, name='save_attendance'),
    path('save-attendance-temp/', views.save_attendance_temp, name='save_attendance_temp'),
    path('event_participant_list/', views.event_participant_list, name='event_participant_list'),
    path('event_participant_list_for_left/', views.event_participant_list_for_left, name='event_participant_list_for_left'),
    path("hello/",views.hello, name="hello"),
    path("branches/",views.branches, name="branches"),    
    path("tag_with_event/",views.tag_with_event, name="tag_with_event"),
    path("load-event-tag/",views.load_event_tag, name="ajax-load-event-tag"),

    # load events
    path("get-events/", views.get_events, name="get_events"),
    path("get-events-schedule/", views.get_events_schedule, name="get_events_schedule"),

    # tag participant to event
    path("event-schedule/", views.event_schedule, name="event_schedule"),
    path("tag-participant-to-event-show/",views.tag_participant_to_event_show, name="tag_participant_to_event_show"),
    path("tag-participant-to-event-show-left/",views.tag_participant_to_event_show_left, name="tag_participant_to_event_show_left"),
    path("tag-participant-to-event-show-right/",views.tag_participant_to_event_show_right, name="tag_participant_to_event_show_right"),
    path("tag-participant-to-event/",views.tag_participant_to_event, name="tag_participant_to_event"),
    path("tag-participant-remove/",views.tag_participant_remove, name="tag_participant_remove"),    
    path("save-from-list/",views.save_from_list, name="save_from_list"),    
    path('attendance/report/', views.attendance_report, name='attendance_report'),
#     path('',views.staff_list_get_image,name='staff_list_get_image'),
#     path('staff-search/', views.staff_search, name="staff_search"),

    path("search-participant/",views.search_participant, name="search_participant"),    
    path("search-by-reg-no/", views.bulk_reg_search, name="bulk_reg_search"),
    path("search-by-reg-no/download/<str:export_format>/", views.bulk_reg_download, name="bulk_reg_download"),
    path("search-participant-regno/",views.search_participant_regno, name="search-participant-regno"),    
    path("update-qr-from-temp/",views.update_qr_from_temp, name="update-qr-from-temp"),   
    
    
    path("events-schedule-list/", views.events_schedule_list, name="events-schedule-list"),

    path("event-schedule/get/<int:id>/", views.get_event_schedule, name="get_event_schedule"),
    path("event-schedule/update/", views.update_event_schedule, name="update_event_schedule"),
    path("event-schedule/delete/<int:id>/", views.delete_event_schedule, name="delete_event_schedule"),
    

   
    # Add attendance view
    path('attendance/new/', views.attendance_new, name='attendance_new'),
    path('attendance_/', views.attendance_list, name='attendance_list'),
    
    path('attendance/add/', views.save_attendance, name='add_attendance'),
    path('attendance/get/<int:id>/', views.get_attendance, name='get_attendance'),
    path('attendance/update/', views.update_attendance, name='update_attendance'),
    path('attendance/delete/<int:id>/', views.delete_attendance, name='delete_attendance'),

 
    
]
