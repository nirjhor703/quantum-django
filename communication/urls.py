from django.http import HttpResponse
from . import views
from django.contrib import admin
from django.urls import path
from django.shortcuts import render

urlpatterns = [
    # path('', views.events_home, name='events_home'),
    path('communicator-list/', views.communicator_list, name='communicator_list'),
    path('communicator-add/', views.communicator_add, name='communicator_add'),
    path('communicator-remove/', views.communicator_remove, name='communicator_remove'),
    path('communication-remove/', views.communication_remove, name='communication_remove'),
    path('communication-remove-feedback/', views.communication_remove_feedback, name='communication_remove_feedback'),
    path('load-table-right/', views.load_table_right, name='load_table_right'),
    path('load-table-left/', views.load_table_left, name='load_table_left'),
    path('communication-list/', views.communication_list, name='communication_list'),
    path('communication-feedback-list/', views.communication_feedback_list, name='communication_feedback_list'),
    path('get-communication-feedback-existing-list/', views.get_communication_feedback_existing_list, name='get_communication_feedback_existing_list'),
    path('communication-load-feedback-type/', views.communication_load_feedback_type, name='communication_load_feedback_type'),
    path('save-communication-from-list/', views.save_communication_from_list, name='save_communication_from_list'), 
    path('save-communication-feedback/', views.save_communication_feedback, name='save_communication_feedback'), 
    path('communicator-load-table-left/', views.communicator_load_table_left, name='communicator_load_table_left'),
    path('search-communication-list-right/', views.search_communication_list_right, name='search_communication_list_right'),
    path('search-participant-right/', views.search_participant_right, name='search_participant_right'),
    # path('add-event/', views.add_event, name='add_event'),
    # path('edit-event/<int:id>/', views.edit_event, name='edit_event'),
    # path('delete-event/<int:id>/', views.delete_event, name='delete_event'),
]
