function saveAttendanceTemp(item_temp) {
    console.log(item_temp.event_id);
    console.log(item_temp.qr_url);
    console.log(item_temp.date); 
    $.ajax({
        url: '/save-attendance-temp/',
        method: 'POST',
        data: {
            'event_id': item_temp.event_id,
            'qr_url': item_temp.qr_url,
            'date': item_temp.date,
            'csrfmiddlewaretoken': $('input[name=csrfmiddlewaretoken]').val()
        },
        success: function(response) {
            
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

            triggerAttendanceCount()
        },
        error: function(xhr, status, error) {
            alert("Server error: " + error);
        }
    });
}
