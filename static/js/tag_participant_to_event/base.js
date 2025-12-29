$(document).ready(function(){

    const event_id = $('#event').val();  // get event from dropdown
    
    console.log(event_id);

    $.ajax({
        url: '/tag-participant-to-event-show/',
        method: 'GET',
        data: {
            'event': event_id,
            'data_all': data_all,
            'data_left': data_left,
        },
        dataType: 'json',
        success: function(response) {

            // Clear existing table body
            $('#tableBodyRight').empty();

            if (response && response.length > 0) {
                // Loop through response and append rows to table
                $.each(response, function(index, data_all) {
                    var row = `<tr>
                        <td>${data_all.sl}</td>
                        <td>${data_all.u_name}</td>
                        <td>${data_all.reg_no}</td>
                        <td>${data_all.phone}</td>
                        <td>${data_all.gender}</td>
                        <td>${data_all.branch || ''}</td>
                        <td>
                            <img src="/media/${data_all.sl}.jpeg" 
                                alt="Photo" 
                                style="max-width:40px; max-height:40px;" 
                                class="img-thumbnail"
                                onerror="this.onerror=null;this.src='/media/none.jpg';">
                        </td>
                        <td>                                
                            <button type="button" class="btn btn-sm btn-danger removeBtnLeft" onclick="reloadLeftTable()">R</button>
                        </td>
                    </tr>`;
                    $('#tableBodyRight').append(row);
                });

            } else {
                // Handle no data case
                $('#tableBody').append('<tr><td colspan="3">No data found</td></tr>');
            }            

            // if (response.status === 'success') {
            //     alert("✅ Save successful!");
            // } 
            // else if (response.status === 'exists') {
            //     alert("⚠️ Attendance already EXISTS");
            // } 
            // else {
            //     alert("❌ Error: " + response.message);
            // }
        },
        error: function(xhr, status, error) {
            alert("❌ Server error: " + error);
        }
    });

});
