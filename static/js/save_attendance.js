function saveAttendance(item) {
    console.log(item.event_id);
    console.log(item.reg_no);
    console.log(item.date); 
    $.ajax({
        url: '/save-attendance/',
        method: 'POST',
        data: {
            'event_id': item.event_id,
            'reg_no': item.reg_no,
            'date': item.date,
            'csrfmiddlewaretoken': $('input[name=csrfmiddlewaretoken]').val()
        },
        success: function(response) {
            triggerAttendanceCount()
            if (response.status === 'success') {
                // alert(response.message);
                $('#cardMsg')
                .text(response.message)
                .removeClass()
                .css({
                    'background-color': 'green',
                    'color': 'white',
                    'padding': '10px',
                    'border-radius': '6px'
                });                 
            } else if (response.status === 'exists') {
                // alert("⚠️ " + response.message);
                $('#cardMsg')
                .text(response.message)
                .removeClass()
                .css({
                    'background-color': 'orange',
                    'color': '#fff',
                    'padding': '10px',
                    'border-radius': '6px'
                });
            } else {
                alert("❌ Error: " + response.message);
            }
        },
        error: function(xhr, status, error) {
            alert("Server error: " + error);
        }
    });
}
