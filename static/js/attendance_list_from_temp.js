$(document).ready(function() {
    let offset_left = 0;
    const limit_left = 20;
    let loading_left = false;
    let allLoaded_left = false;

    function loadMoreDataLeft() {
        if (loading_left || allLoaded_left) return;
        loading_left = true;

        const event_id = $('#event').val();
        const selectedDate = document.getElementById('att_date').value;

        $.ajax({
            url: '/init-attendance-from-temp/',
            method: 'GET',
            data: {
                event: event_id,
                att_date: selectedDate,
                offset: offset_left,
                limit: limit_left,                
            },
            dataType: 'json',
            success: function(response) {
                const tbody = $('#tableBodyLeft');

                // Expect response.data or response.data_left
                const dataList = response.data || response.data_left || [];

                if (dataList.length === 0) {
                    allLoaded_left = true;
                    if (offset_left === 0) {
                        tbody.html('<tr><td colspan="8" class="text-center">No data found</td></tr>');
                    }
                    return;
                }

                $.each(dataList, function(index, item) {
                    const row = `
                        <tr data-qrurl="${item.qr_url}">           
                            <td>${index + 1}</td> <!-- Serial Number -->   
                            <td>
                                <a href="${item.qr_url}" target="_blank">${item.qr_url}</a>
                            </td>                   
                            <td>
                                <button type="button" class="btn btn-sm btn-warning updateBtn" 
                                    data-qr_url="${item.qr_url}">
                                    Edit
                                </button>
                                <button type="button" id="myButton" class="btn btn-sm btn-danger removeBtnLeft">
                                    X
                                </button>
                            </td>
                        </tr>`;
                    tbody.append(row);
                });

                offset_left += dataList.length;
                if (dataList.length < limit_left) allLoaded_left = true;
            },
            complete: function() {
                loading_left = false;
            },
            error: function(xhr, status, error) {
                alert("❌ Server error: " + error);
            }
        });
    }

    // ✅ Reload function
    function reloadLeftTable() {
        $('#tableBodyLeft').html('<tr><td colspan="8" class="text-center">Loading...</td></tr>');
        offset_left = 0;
        allLoaded_left = false;
        loadMoreDataLeft();
    }

    window.reloadLeftTable = reloadLeftTable;  // ✅ make it global

    // // ✅ Attach reload button
    // $('#reloadBtnLeft').on('click', reloadLeftTable);

    // ✅ Infinite scroll
    $('#tableContainerLeft').on('scroll', function() {
        const { scrollTop, scrollHeight, clientHeight } = this;
        if (scrollTop + clientHeight >= scrollHeight - 10) {
            loadMoreDataLeft();
        }
    });

    // ✅ Example: load data initially
    reloadLeftTable();

    $(document).on('change', '#event', function() {
        reloadLeftTable();
    });

    // ✅ Attendance Update From Temp
    $(document).on('click', '.updateBtn', function() {
        const temp_qr_url = $(this).data('qr_url'); 
        const attn_date = $('#att_date').val();
        const event_id = $('#event').val();
        const regno = $('#regno').val();
        // const qr_url = $(this).closest('tr').data('qrurl');

        console.log("temp_qr_url-->>: ",temp_qr_url);
        console.log("attn date-->>: ",attn_date);
        console.log("event-->>: ",event_id);
        console.log("regno-->>: ",regno);

        // window.location.href = '/attendance-temp-update-form/?qr_url=' + encodeURIComponent(temp_qr_url);
        // window.location.href = '/attendance-temp-update-form/' +
        //     '?qr_url=' + encodeURIComponent(temp_qr_url) +
        //     '&attn_date=' + encodeURIComponent(attn_date) +
        //     '&event_id=' + encodeURIComponent(event_id);

        if (confirm('Update this participant?')) {
            $.ajax({
                url: '/update-qr-from-temp/',
                method: "POST",
                data: {
                    "regno": regno,
                    "qrurl": temp_qr_url,
                    'csrfmiddlewaretoken': $('input[name=csrfmiddlewaretoken]').val(),
                },
                success: function(data) {    
                    if (data.status === 'success') {
                        alert(data.message);
                        reloadLeftTable();
                    } else if (data.status === 'notfound') {
                        alert("⚠️ " + data.message);
        
                    } else {
                        alert("❌ Error: " + response.message);
                    }

                }
            })
        }
    });

    // ✅ Example: handle remove button click (reload after delete)
    $(document).on('click', '.removeBtnLeft', function() {
        const attn_date = $('#att_date').val();
        const event_id = $('#event').val();        
        const qr_url = $(this).closest('tr').data('qrurl');

        console.log("event-->>: ",event_id);
        console.log("date-->>: ",attn_date);       

        if (confirm('Remove this participant?')) {
            // $.post('/attendance-remove/', { event: event_id, reg_no: reg_no, att_date: attn_date })
            // .done(() => reloadRightTable_attendance_list());

            $.ajax({
                url: "{% url 'attendance-remove-from-temp' %}",
                method: 'POST',
                data: {
                    // event: event_id,
                    // att_date: attn_date, 
                    qr_url: qr_url,
                    csrfmiddlewaretoken: $('input[name="csrfmiddlewaretoken"]').val()
                },
                // dataType: 'json',
                success: function(response) {
                    loadMoreDataLeft();
                },
                error: function(xhr, status, error) {
                    alert("❌ Error removing attendance: " + error);
                }
            })
        }
    });
    
});