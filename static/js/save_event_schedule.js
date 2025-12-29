$(document).ready(function(){
    $('#saveBtn').click(function(e) {
            e.preventDefault();   // stop the page from reloading

        const event_id = $('#event').val();  // get event from dropdown
        const schedule_date = document.getElementById('schedule_date').value;
       
        console.log(event_id);
        console.log(schedule_date);

        $.ajax({
            url: '/event-schedule/',
            method: 'POST',
            headers: { "X-CSRFToken": csrftoken },  // ✅ this is critical
            data: {
                'event': event_id,
                'date': schedule_date,
            },
            success: function(response) {
                if (response.status === 'success') {
                    alert(response.message,"✅ Save successful!");
                } 
                else if (response.status === 'exists') {
                    alert(response.message,"⚠️ Schedule already EXISTS");
                } 
                else {
                    alert("❌ Error: " + response.message);
                }
            },
            error: function(xhr, status, error) {
                alert("❌ Server error: " + error);
            }
        });
    });
});
