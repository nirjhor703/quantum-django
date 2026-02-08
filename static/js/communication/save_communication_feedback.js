$(document).ready(function() {

    $('#processBtn').click(function() {
        const textValue = $('#myTextArea').val().trim();
        const reg_no = $('#reg-no').val(); //communicator Reg-no

        if (!reg_no) return alert("⚠️ Please select a communicator.");
        if (!textValue) return alert("⚠️ Please enter reg_no values for communication.");

        const reg_list = textValue.split('\n').map(line => line.trim()).filter(line => line !== '');

        $.ajax({
            url: '/save-communication-from-list/',
            type: 'POST',
            headers: { 'X-CSRFToken': csrftoken },
            data: {
                reg_no: reg_no,
                reg_list: JSON.stringify(reg_list)
            },
            success: function(response) {
                reloadRightTable();
                alert(response.message);
            },
            error: function(xhr, status, error) {
                alert("❌ Server Error: " + error);
            }
        });
    });
});