from django.urls import path
from . import views

urlpatterns = [
    # path('', views.events_home, name='events_home'),
    path('get-branches/', views.get_branches, name='get_branches'),
    # path('add-event/', views.add_event, name='add_event'),
    # path('edit-event/<int:id>/', views.edit_event, name='edit_event'),
    # path('delete-event/<int:id>/', views.delete_event, name='delete_event'),
]
