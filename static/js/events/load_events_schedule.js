$(document).ready(function() {
    // 1️⃣ Set today's date when page loads
    const today = new Date().toISOString().split('T')[0];
    $('#att_date').val(today);

    // 2️⃣ Load events for today's date immediately
    loadEvents(today);

    // 3️⃣ Also reload when user changes the date
    $('#att_date').on('change', function() {
        const selectedDate = $(this).val();
        if (selectedDate) {
            loadEvents(selectedDate);
        }
    });

    // 🔹 Common function to fetch events
    function loadEvents(dateValue) {
        $.ajax({
            url: '/get-events-schedule/',
            method: 'GET',
            data: { "att_date": dateValue },
            success: function(response) {
                const events = response.events || [];
                const $select = $('#event');
                $select.empty();

                if (events.length === 0) {
                    $select.append('<option value="">-- No Events Found --</option>');
                    return;
                }

                $.each(events, function(index, e) {
                    $select.append(`<option value="${e.id}">${e.name}</option>`);
                });

                // ✅ Auto-select first event and trigger change
                $select.val(events[0].id).trigger('change');
            },
            error: function() {
                alert("Failed to load events");
            }
        });
    }
});

// $(document).ready(function() {
//     $('#att_date').on('change', function() {
//         const today = new Date().toISOString().split('T')[0];
//         $('#att_date').val(today).trigger('change');
//         const selectedDate = $(this).val();
//         if (!selectedDate) return;

//         $.ajax({
//             url: '/get-events-schedule/',
//             method: 'GET',
//             data: {"att_date": selectedDate},
//             success: function(response) {
//                 const events = response.events || [];
//                 const $select = $('#event');
//                 $select.empty();

//                 if (events.length === 0) {
//                     $select.append('<option value="">-- No Events Found --</option>');
//                     return;
//                 }

//                 $.each(events, function(index, e) {
//                     $select.append(`<option value="${e.id}">${e.name}</option>`);
//                 });

//                 // ✅ Auto-select first event
//                 $select.val(events[0].id).trigger('change');
//             },
//             error: function() {
//                 alert("Failed to load events");
//             }
//         });
//     });
// });

