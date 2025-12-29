$(document).ready(function() {

    $('#searchBtn').click(function() {
        const textValue = $('#myTextArea').val().trim();
        const event_id = $('#event').val();

        if (!event_id) return alert("⚠️ Please select an event.");
        if (!textValue) return alert("⚠️ Please enter reg_no values.");

        const reg_list = textValue.split('\n').map(line => line.trim()).filter(line => line !== '');

        $.ajax({
            url: '/save-from-list/',
            type: 'POST',
            headers: { 'X-CSRFToken': csrftoken },
            data: {
                event: event_id,
                reg_list: JSON.stringify(reg_list)
            },
            success: function(response) {
                alert(response.message);
            },
            error: function(xhr, status, error) {
                alert("❌ Server Error: " + error);
            }
        });
    });
});