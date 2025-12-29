$(document).ready(function(){
    $(document).on('click', '.removeBtnLeft', function(e) {
        e.preventDefault();

        const event_id = $('#event').val();  // get event from dropdown
        const reg_no = $(this).closest('tr').data('regno');        
       
        console.log(event_id);
        console.log(reg_no);

        $.ajax({
            url: '/tag-participant-remove/',
            method: 'POST',
            headers: { "X-CSRFToken": csrftoken },  // ✅ this is critical
            data: {
                'event': event_id,
                'reg_no': reg_no,
            },
            success: function(response) {
                if (response.status === 'remove') {
                    alert("✅ Remove successful!");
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
