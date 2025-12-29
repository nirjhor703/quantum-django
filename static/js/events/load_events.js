
    $(document).ready(function() {
        // When page loads, fetch events
        $.ajax({
            url: '/get-events/',
            method: 'GET',
            success: function(response) {
                let events = response.events;
                let $select = $('#event');
                $select.empty(); // Clear existing options
                // $select.append('<option value="">-- Select Event --</option>');
                $.each(events, function(index, e) {
                    $select.append(`<option value="${e.id}">${e.name}</option>`);
                });

                // ✅ Automatically trigger table load for first event
                if (events.length > 0) {
                    const firstEventId = events[0].id;
                    $select.val(firstEventId).trigger('change');
                }
            },
            error: function() {
                alert("Failed to load events");
            }
        });
    });
    
    