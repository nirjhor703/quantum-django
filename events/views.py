from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone
from .models import Events
from django.contrib.auth.decorators import login_required


from accounts.decorators import login_required_session


def events_home(request):
    """Render event list page with existing events"""
    data = Events.objects.all().order_by('-id') 
    return render(request, 'events/event_list.html', {'data': data})

def get_events(request):
    """Return events for table reload via AJAX"""
    events = list(
        Events.objects.all().order_by('-id').values('id', 'name', 'all', 'status')
    )
    return JsonResponse({'events': events})

@csrf_exempt
def add_event(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        all_value = request.POST.get('all')
        status = int(request.POST.get('status'))  
        event = Events.objects.create(
            name=name,
            all=all_value,
            status=status,
            added_at=timezone.now(),
            updated_at=timezone.now()
        )
        return JsonResponse({
            'message': 'Event added successfully!',
            'event': {
                'id': event.id,
                'name': event.name,
                'all': event.all,
                'status': event.status
            }
        })

@csrf_exempt
def edit_event(request, id):
    event = get_object_or_404(Events, id=id)
    if request.method == 'POST':
        event.name = request.POST.get('name')
        event.all = request.POST.get('all')
        event.status = int(request.POST.get('status'))  
        event.updated_at = timezone.now()
        event.save()
        return JsonResponse({
            'message': 'Event updated successfully!',
            'event': {
                'id': event.id,
                'name': event.name,
                'all': event.all,
                'status': event.status
            }
        })

@csrf_exempt
def delete_event(request, id):
    event = get_object_or_404(Events, id=id)
    event.delete()
    return JsonResponse({'message': 'Event deleted successfully!'})
