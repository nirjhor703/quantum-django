$(document).ready(function(){
    $(document).on('click', '.searchBtnRight', function(e) {
        e.preventDefault();

        // Get the data from the current row
        // const row = $(this).closest('tr');
        // const event_id = $('#event').val();          // example: selected event from dropdown
        // const reg_no = row.find('td:eq(2)').text();  // 3rd column (reg_no)

        const event_id = $('#event').val();  // get event from dropdown
        const reg_no = $(this).closest('tr').data('regno');
        
        // const csrftoken = $('input[name=csrfmiddlewaretoken]').val(); // Django puts this in forms?
        
        console.log(event_id);
        console.log(reg_no);

        $.ajax({
            url: '/tag-participant-to-event/',
            method: 'POST',
            headers: { "X-CSRFToken": csrftoken },  // ✅ this is critical
            data: {
                'event': event_id,
                'reg_no': reg_no,
            },
            success: function(response) {
                if (response.status === 'success') {
                    alert("✅ Save successful!");
                } 
                else if (response.status === 'exists') {
                    alert("⚠️ Attendance already EXISTS");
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
