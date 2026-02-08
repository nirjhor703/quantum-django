$(document).ready(function() {
    $('#tableBodyFeedbackType').empty(); // ✅ clear table
    let offset = 0;
    const limit = 20;
    let loading = false;
    let allLoaded = false;

    function loadMoreDatafeedback() {
        if (loading || allLoaded) return;
        loading = true;

        // const all_search_feedback = $('#all_search_feedback').val() || '';

        $.ajax({
            url: '/communication-load-feedback-type/',
            method: 'GET',
            data: {
                offset: offset,
                limit: limit,
            },
            dataType: 'json',
            success: function(response) {
                $('#tableBodyFeedbackType').empty(); // ✅ clear table
                const tbody = $('#tableBodyFeedbackType');

                // Expect response.data or response.data_feedback_type
                const dataList = response.data || response.data_feedback_type || [];

                if (dataList.length === 0) {
                    allLoaded = true;
                    if (offset === 0) {
                        tbody.html('<tr><td colspan="8" class="text-center">No data found</td></tr>');
                    }
                    return;
                }

                $.each(dataList, function(index, item) {
                    const row = `
                        <tr class="class-row"
                            data-id="${item.id}"
                            data-feedbacktype="${item.feedback}">
                            <td>${item.id}</td>
                            <td>${item.feedback}</td>
                            <td>
                                <input type="text" class="form-control" id="comment_feedback" name="comment_feedback" placeholder="Comment..." style="width:auto; min-width:600px;">
                            </td>
                            <td>
                                <button type="button" class="btn btn-sm btn-success addToBtnFeedback" data-id="${item.id}">Add</button>
                            </td>                            
                        </tr>`;
                    tbody.append(row);
                });

                offset += dataList.length;
                if (dataList.length < limit) allLoaded = true;
            },
            complete: function() {
                loading = false;
            },
            error: function(xhr, status, error) {
                alert("❌ Server error: " + error);
            }
        });
    }

    // ✅ Reload function
    function reloadfeedbackTable() {
        $('#tableBodyfeedbackType').html('<tr><td colspan="8" class="text-center">Loading...</td></tr>');
        offset = 0;
        allLoaded = false;
        loadMoreDatafeedback();
    }

    window.reloadfeedbackTable = reloadfeedbackTable;  // ✅ make it global

    // // ✅ Attach reload button
    // $('#reloadBtnfeedback').on('click', reloadfeedbackTable);

    // ✅ Infinite scroll
    $('#tableContainerfeedback').on('scroll', function() {
        const { scrollTop, scrollHeight, clientHeight } = this;
        if (scrollTop + clientHeight >= scrollHeight - 10) {
            loadMoreDatafeedback();
        }
    });

    // ✅ Example: load data initially
    reloadfeedbackTable();

    $(document).on('click', '#searchBtnfeedback', function(e) {
        e.preventDefault();
        offset = 0;
        allLoaded = false;
        reloadfeedbackTable();
    });

    // ✅ Example: handle remove button click (reload after delete)
    // $(document).on('click', '.addToBtnFeedback', function () {
    //     const id = $(this).data('id');

    //     console.log("id-->>: ",id);
    //     alert(id);

    //     if (!id) {
    //         alert('Invalid registration number');
    //         return;
    //     }

    //     if (confirm('Remove this communicator?')) {
    //         $.ajax({
    //             url: '/communicator-remove/',
    //             type: 'POST',
    //             data: { id: id },
    //             headers: {
    //                 'X-CSRFToken': getCookie('csrftoken') // Django CSRF
    //             },
    //             success: function (response) {
    //                 reloadfeedbackTable();
    //             },
    //             error: function (xhr) {
    //                 alert('❌ Failed to remove communicator');
    //             }
    //         });
    //     }
    // });


    $(document).on('click', '.addToBtnFeedback', function () {
        const $row = $(this).closest('tr');        

        document.getElementById("communication-reg-no").value

        if (document.getElementById("reg-no").value.length === 0) {
            alert('Communicator:\n⚠️ No record selected as communicator.');
            return;
        }
        if (document.getElementById("communication-reg-no").value.length === 0) {
            alert('Communication With:\n⚠️ No record found in communication list..............');
            return;
        }
        if ($('#tableBodyRight tr').length == 0) {
            alert('⚠️ No record found in communication list.');
            return;
        }
        // if ($('#tableBodyRightFeedback tr').length > 0) {
        //     alert('⚠️ A row already exists in the right table');
        //     return;
        // }

        //============================================
        // Clone the row ////////////////////////////
        //============================================

        // const $newRow = $row.clone();

        // // Change button to Remove
        // $newRow.find('button')
        //     .removeClass('btn-success addToBtnFeedback')
        //     .addClass('btn-danger removeBtnFeedback')
        //     .text('Remove');

        // // Append to right table
        // $('#tableBodyRightFeedback').append($newRow);
        
        // // Remove from left table (optional)
        // $row.remove();

        //============================================
        const row = $(this).closest('tr');

        const feedback_id = row.data('id');
        const feedbacktype = row.data('feedbacktype');
        const communicator_regno = $('#reg-no').val() || '';
        const communication_regno = $('#communication-reg-no').val() || '';
        const comment_feedback = row.find('input[name="comment_feedback"]').val() || '';

        console.log("feedback_id-->>: ", feedback_id);
        console.log("feedback-->>: ", feedbacktype);
        console.log("communicator_regno-->>: ", communicator_regno);
        console.log("communication_regno-->>: ", communication_regno);
        console.log("comment_feedback-->>: ", comment_feedback);
        // alert(id);

        if (!feedback_id) {
            alert('Invalid registration number');
            return;
        }

        $.ajax({
            url: '/save-communication-feedback/',
            type: 'POST',
            data: { 
                feedback_id: feedback_id,
                communicator_regno: communicator_regno,
                communication_regno: communication_regno,
                comment_feedback: comment_feedback,
            },
            headers: {
                'X-CSRFToken': getCookie('csrftoken') // Django CSRF
            },
            success: function (response) {
                const reg_no = $('#communication-reg-no').val();
                loadExistingFeedback(reg_no);
                alert('Save successful.');
            },
            error: function (xhr) {
                alert('❌ Failed to remove communicator');
            }
        });

        //============================================

    });

    $(document).on('click', '.removeBtnFeedback', function () {
        const $row = $(this).closest('tr');

        // Clone the row
        const $newRow = $row.clone();

        // Change button to Remove
        $newRow.find('button')
            .removeClass('btn-danger removeBtnFeedback')
            .addClass('btn-success addToBtnFeedback')
            .text('Add');
           
        // Append to right table
        $('#tableBodyFeedbackType').append($newRow);
        
        // Remove from left table (optional)
        $row.remove();
        reloadfeedbackTable();
    });

});