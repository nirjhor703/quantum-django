// static/js/events/event_crud.js

// 1️⃣ Toast function (must be outside $(document).ready)
function showToast(msg){
    document.getElementById('toastBody').innerText = msg;
    let toastEl = document.getElementById('liveToast');
    let toast = new bootstrap.Toast(toastEl);
    toast.show();
}

$(document).ready(function(){

    function loadEventsTable(){
        $.get('/events/get-events/', function(res){
            let tbody = '';
            if(res.events.length === 0){
                tbody = '<tr><td colspan="4" class="text-muted">No events available</td></tr>';
            } else {
                res.events.forEach(function(e){
                    tbody += `<tr>
                        <td>${e.name}</td>
                        <td>${e.all}</td>
                        <td>${e.status==1 ? 'Active' : 'Inactive'}</td>
                        <td>
                            <button class="edit-btn btn btn-warning btn-sm" data-id="${e.id}" data-name="${e.name}" data-all="${e.all}" data-status="${e.status}">Edit</button>
                            <button class="delete-btn btn btn-danger btn-sm" data-id="${e.id}">Delete</button>
                        </td>
                    </tr>`;
                });
            }
            $('#eventsTable tbody').html(tbody);
        });
    }

    // Add Event
    $('#addEventForm').submit(function(e){
        e.preventDefault();
        $.post('/events/add-event/', $(this).serialize(), function(res){
            $('#addEventForm')[0].reset();
            showToast(res.message);
            loadEventsTable();
        });
    });

    // Open Edit Modal
    $(document).on('click', '.edit-btn', function(){
        $('#editEventId').val($(this).data('id'));
        $('#editEventName').val($(this).data('name'));
        $('#editEventAll').val($(this).data('all'));
        $('#editEventStatus').val($(this).data('status'));
        $('#editEventModal').modal('show');
    });

    // Edit Event
    $('#editEventForm').submit(function(e){
        e.preventDefault();
        let id = $('#editEventId').val();
        $.post('/events/edit-event/' + id + '/', $(this).serialize(), function(res){
            $('#editEventModal').modal('hide');
            showToast(res.message);
            loadEventsTable();
        });
    });

    // Delete Event
    $(document).on('click', '.delete-btn', function(){
        let id = $(this).data('id');
        if(!confirm("Delete this event?")) return;
        $.post('/events/delete-event/' + id + '/', {'csrfmiddlewaretoken': $('[name=csrfmiddlewaretoken]').val()}, function(res){
            showToast(res.message);
            loadEventsTable();
        });
    });

    // Initial load
    loadEventsTable();

});
