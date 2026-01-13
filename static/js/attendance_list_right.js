
$(document).ready(function() {

    let attn_date = "";  // ✅ Global variable

    $(document).on('click', '#tableBodyLeft tr', function() {
        attn_date = $(this).data('attn_date');  // get value from data-attn_date        
        $('#att_date').val(attn_date);                // set to input

        offset_right = 0;
        allLoaded_right = false;
        
        reloadRightTable_attendance_list();
        triggerAttendanceCount();
        
    });

    let offset_right = 0;
    const limit_right = 20;
    let loading_right = false;
    let allLoaded_right = false;

    function loadMoreDataRight() {
        
        if (loading_right || allLoaded_right) return;
        loading_right = true;

        const event_id = $('#event').val();
        const all_search_right = $('#all_search_right').val() || '';

        console.log("event: ",event_id);
        console.log("date: ",attn_date);

        // ✅ Don't continue if event/date missing
        if (!event_id || !attn_date) {
            console.log("⚠️ Missing event or date");
            loading_right = false;
            return;
        }

        $.ajax({
            url: '/attendance-list-right/',
            method: 'GET',
            data: {
                event: event_id,
                att_date: attn_date,  // ✅ use global variable
                offset: offset_right,
                limit: limit_right,
                all_search_right: all_search_right,
            },
            dataType: 'json',
            success: function(response) {
                console.log("success event: ",event_id);
                console.log("success date: ",attn_date);

                const tbody = $('#tableBodyRight');

                // Expect response.data or response.data_right
                const dataList = response.data || response.data_all || [];

                if (dataList.length === 0) {
                    allLoaded_right = true;
                    if (offset_right === 0) {
                        tbody.html('<tr><td colspan="8" class="text-center">No data found</td></tr>');
                    }
                    return;
                }

                $.each(dataList, function(index, item) {
                    const row = `
                        <tr data-regno="${item.reg_no}">
                            <td>${item.sl}</td>
                            <td>${item.u_name}</td>
                            <td>${item.reg_no}</td>
                            <td>${item.phone}</td>
                            <td>${item.gender}</td>
                            <td>${item.branch || ''}</td>
                            <td>
                                <img src="/media/${item.sl}.jpeg"
                                    alt="Photo"
                                    style="max-width:40px; max-height:40px;"
                                    class="img-thumbnail"
                                    onerror="this.onerror=null;this.src='/media/none.jpg';">
                            </td>
                            <td>                                
                                <button type="button" class="btn btn-sm btn-warning removeBtnRight"
                                    data-regno="${item.reg_no}">
                                    ❌
                                </button>                                
                            </td>
                        </tr>`;
                    tbody.append(row);
                });

                offset_right += dataList.length;
                if (dataList.length < limit_right) allLoaded_right = true;

                const tot_count_right = response.count_right; 
                $('#tot_row_right').text(tot_count_right);
            },
            complete: function() {
                loading_right = false;
            },
            error: function(xhr, status, error) {
                alert("❌ Server error: " + error);
            }
        });
    }

    // ✅ Reload function
    function reloadRightTable() {
        $('#tableBodyRight').html('<tr><td colspan="8" class="text-center">Loading...</td></tr>');
        offset_right = 0;
        allLoaded_right = false;
        loadMoreDataRight();
    }

    window.reloadRightTable_attendance_list = reloadRightTable; // ✅ make it global

    // // ✅ Attach reload button
    // $('#reloadBtnRight').on('click', reloadRightTable);

    // ✅ Infinite scroll
    $('#tableContainerRight').on('scroll', function() {
        const { scrollTop, scrollHeight, clientHeight } = this;
        if (scrollTop + clientHeight >= scrollHeight - 10) {
            loadMoreDataRight();
        }
    });

    // ✅ Example: load data initially
    reloadRightTable_attendance_list();

    $(document).on('change', '#event', function() {
        reloadRightTable_attendance_list();
    });

    $(document).on('click', '#searchBtnRight', function(e) {
        e.preventDefault();
        offset_right = 0;
        allLoaded_right = false;
        reloadRightTable_attendance_list();
    });

    // ✅ Example: handle remove button click (reload after delete)
    $(document).on('click', '.removeBtnRight', function() {
        const reg_no = $(this).data('regno');
        const event_id = $('#event').val();
        const attn_date = $('#att_date').val();

        console.log("event-->>: ",event_id);
        console.log("reg_no-->>: ",reg_no);
        console.log("date-->>: ",attn_date);       

        if (confirm('Remove this participant?')) {
            // $.post('/attendance-remove/', { event: event_id, reg_no: reg_no, att_date: attn_date })
            // .done(() => reloadRightTable_attendance_list());

            $.ajax({
                url: '/attendance-remove/',
                method: 'POST',
                data: {
                    event: event_id,
                    reg_no: reg_no,
                    att_date: attn_date, 
                    csrfmiddlewaretoken: $('input[name="csrfmiddlewaretoken"]').val()

                },
                dataType: 'json',
                success: function(response) {
                    reloadRightTable_attendance_list();
                },
                error: function(xhr, status, error) {
                    alert("❌ Error removing attendance: " + error);
                }
            })
        }
    });
        
});
