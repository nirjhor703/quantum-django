$(document).ready(function(){

    $('#processBtn').click(function(e) {
        e.preventDefault();   // stop the page from reloading
        // var event_id = $('#event').val();
        const event_id = $('#event').val();
        const textValue = $('#myTextArea').val().trim();
        // const attendance_date = document.getElementById('attendance_date').value;
        const attendance_date = $('#att_date').val();

        if (!event_id) return alert("⚠️ Please select an event.");
        if (!textValue) return alert("⚠️ Please enter reg_no values.");

        const reg_list = textValue.split('\n').map(line => line.trim()).filter(line => line !== '');
        console.log(reg_list);

        $.ajax({
            url: '/save-attendance-from-signature/',
            // url: "{% url 'save_attendance_from_signature' %}",
            type: 'POST',
            headers: { 'X-CSRFToken': csrftoken },
            data: {
                "event": event_id,                
                "att_date": attendance_date,
                reg_list: JSON.stringify(reg_list)
            },
            success: function(data) {    
                alert(data.message);
            },
            error: function(xhr, status, error) {
                alert("❌ Server Error: " + error);
            }
        });
    });
});