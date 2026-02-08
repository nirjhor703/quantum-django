let dataList = [];   // ✅ GLOBAL
let currentIndex = -1;
let offset = 0;
let query = "";

$(document).ready(function() {
    let offset_right = 0;
    const limit_right = 20;
    let loading_right = false;
    let allLoaded_right = false;

    function loadMoreDataRight() {
        if (loading_right || allLoaded_right) return;
        loading_right = true;

        const reg_no = $('#reg-no').val() || '';
        const all_search_right = $('#all_search_right').val() || '';

        // console.log("reg_no-->>: ",reg_no);
        console.log('all_search_right');

        $.ajax({
            url: '/search-communication-list-right/',
            method: 'GET',
            data: {
                offset: offset_right,
                limit: limit_right,
                reg_no: reg_no,
                all_search_right: all_search_right,
            },
            dataType: 'json',
            success: function(response) {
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
                    let buttonHtml = '';

                    if (currentPage == 'communication_feedback_list') {
                        buttonHtml = `
                            <button type="button"
                                class="btn btn-sm btn-danger removeBtnRight"
                                style="display:none"
                                data-regno="${item.reg_no}">
                                X
                            </button>
                        `;
                    } else if (currentPage == 'communication_list') {
                        buttonHtml = `<button type="button"
                            class="btn btn-sm btn-danger removeBtnRight"
                            data-regno="${item.reg_no}">
                            X
                        </button>`;
                    }
                    const row = `
                        <tr class="class-row"
                            data-index="${offset_right + index}"
                            data-regno="${item.reg_no}"
                            data-name="${item.u_name}"
                            data-phone="${item.phone}"
                            data-branch="${item.branch || ''}"
                            data-sl="${item.sl || ''}"
                            data-qt-status="${item.qt_status || ''}">
                            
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
                                ${buttonHtml}                              
                            </td>
                        </tr>`;
                    tbody.append(row);
                });

                offset_right += dataList.length;
                if (dataList.length < limit_right) allLoaded_right = true;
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

    window.reloadRightTable = reloadRightTable; // ✅ make it global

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
    reloadRightTable();

    $(document).on('click', '#tableBodyLeft tr', function () {
        const reg_no = $(this).data('regno');
        $('#reg-no').val(reg_no);
        reloadRightTable();
    });

    $(document).on('click', '#searchBtnRight', function(e) {
        e.preventDefault();
        offset_right = 0;
        allLoaded_right = false;
        reloadRightTable();
    });

    // ✅ Example: handle remove button click (reload after delete)
    $(document).on('click', '.removeBtnRight', function () {
        const reg_no = $(this).data('regno');

        console.log("reg_no-->>: ",reg_no);
        alert(reg_no);

        if (!reg_no) {
            alert('Invalid registration number');
            return;
        }

        if (confirm('Remove this communicator?')) {
            $.ajax({
                url: '/communication-remove/',
                type: 'POST',
                data: { reg_no: reg_no },
                headers: {
                    'X-CSRFToken': getCookie('csrftoken') // Django CSRF
                },
                success: function (response) {
                    reloadRightTable();
                },
                error: function (xhr) {
                    alert('❌ Failed to remove communicator');
                }
            });
        }
    });

    // ----------------------------
    // Add participant button
    // ----------------------------
    $(document).on('click', '.addToEventBtnRight', function(e) {
        e.preventDefault(); // stop form submission
        const tr = $(this).closest('tr');
        const reg_no = tr.data('regno');
        
        console.log("reg_no-->>: ",reg_no);

        if (!reg_no) return alert("❌ No participant selected for communicator");

        if (confirm("Confirm to ADD this participant as communicator?  "  + reg_no)) {
            $.ajax({
                url: '/communicator-add/',
                type: 'POST',
                headers: { 'X-CSRFToken': csrftoken },  // ✅ critical
                data: { regno: reg_no },
                dataType: 'json',
                success: function(response) {
                    console.log("Server returned:", response); // 👈 add this
                    if (response.status === 'success') {
                        reloadRightTable();
                        reloadLeftTable();
                        alert(response.message || "✅ Save successful!");
                    } else if (response.status === 'found') {
                        alert("⚠️ " + response.message);
                    } else {
                        alert(response.message || "Error occurred");
                    }
                },
                error: function(xhr, status, error) {
                    console.log(xhr.responseText); // Debug: see server error
                    alert("❌ Server error: " + error);
                }
            });
        }
    });    


});

$(document).on("click", "#tableBodyRight tr", function () {

    // remove previous highlight
    $("#tableBodyRight tr").removeClass("selected-row");

    // highlight clicked row
    $(this).addClass("selected-row");

    // store index for keyboard navigation
    currentIndex = $(this).index();

    console.log("Row selected:", {
        regno: $(this).data("regno"),
        index: currentIndex
    });
});


$(document).on("click", "#tableBodyRight tr", function () {
    document.getElementById("communication-reg-no").value = $(this).data('regno');
    document.getElementById("communication-name").value = $(this).data('name');
    document.getElementById("communication-mobile").value = $(this).data('phone');
    document.getElementById("communication-branch").value = $(this).data('branch');
    document.getElementById("communication-qt-status").value = $(this).data('qt-status');
    document.getElementById("communication-photo").src = '/media/none.jpg';
    if ($(this).data('sl')) {
        document.getElementById("communication-photo").src = `/media/${$(this).data('sl')}.jpeg`;
    }
    // remove previous highlight
    $("#tableBodyRight tr").removeClass("selected-row");

    // highlight clicked row
    $(this).addClass("selected-row");

    // store index for keyboard navigation
    currentIndex = $(this).index();

    console.log("Row selected:", {
        regno: $(this).data("regno"),
        index: currentIndex
    });

    //------------------------------------------------------
    // show_existing_feedback();

    const reg_no = $(this).data('regno');

    console.log("reg_no-->>: ",reg_no);
    // alert(reg_no);

    loadExistingFeedback(reg_no);
    //------------------------------------------------------

    $('#tableBodyRightFeedback').empty(); // ✅ clear table
    reloadfeedbackTable();    

});

$(document).on('click', '.removeBtnFeedbackExist', function () {
    // const communicator_regno = $('#reg-no').val() || '';
    // const communication_regno = $('#communication-reg-no').val() || '';
    const feedback_existing_id = $(this).data('id');

    console.log("feedback_existing_id-->>: ",feedback_existing_id);
    // console.log("communicator_regno-->>: ",communicator_regno);
    // console.log("communication_regno-->>: ",communication_regno);

    if (!feedback_existing_id) {
        alert('Invalid registration number');
        return;
    }

    if (confirm('Remove existing feedback?')) {
        $.ajax({
            url: '/communication-remove-feedback/',
            type: 'POST',
            data: { 
                feedback_existing_id: feedback_existing_id,
                // communicator_regno: communicator_regno,
                // communication_regno: communication_regno,
            },                
            headers: {
                'X-CSRFToken': getCookie('csrftoken') // Django CSRF
            },
            success: function (response) {
                const reg_no = $('#communication-reg-no').val();
                loadExistingFeedback(reg_no);
            },
            error: function (xhr) {
                alert('❌ Failed to remove communicator');
            }
        });
    }
});

// $(document).on("click", "#tableBodyRight tr", function () {
//     let index = $(this).data("index");
//     if (index === undefined) return;

//     // Get selected product from products array
//     let selectedDataList = dataList[index];
//     if (!selectedDataList) return;
//     // Remove previous highlight
//     $("#tableBodyRight tr").removeClass("selected-row");

//     // Highlight clicked row
//     $(this).addClass("selected-row");
//     currentIndex = index;
//     console.log("Selected:", selectedDataList);

//     // // Set product name and price in input fields
//     // $("#productSearch").val(selectedDataList.name);
//     // $("#price").val(selectedDataList.cp);

//     // // Focus quantity field for quick entry
//     // $("#quantity").focus();
// });

// SINGLE KEYDOWN HANDLER → No duplicates
$(document).on("keydown", function (e) {

    let rows = $("#tableBodyRight tr");
    if (rows.length === 0) return;

    if (e.key === "ArrowDown") {
        e.preventDefault();
        if (currentIndex < rows.length - 1) {
            currentIndex++;
        } else {
            offset += 5;
            loadProducts(query, offset, true);
            loadMoreDataRight();
            currentIndex++;
        }
        highlightRow();
    }

    if (e.key === "ArrowUp") {
        e.preventDefault();
        if (currentIndex > 0) {
            currentIndex--;
        } else if (offset > 0) {
            offset -= 5;
            loadProducts(query, offset);
            loadMoreDataRight();
            currentIndex = 4;
        }
        highlightRow();
    }

    // ENTER → Select a product
    // if (e.key === "Enter") {

    //     // Quantity field e focus thakle skip
    //     if ($("#quantity").is(":focus")) return;

    //     if (currentIndex >= 0 && currentIndex < rows.length) {
    //         e.preventDefault();

    //         let selectedProduct = products[currentIndex];
    //         let pname = selectedProduct.name;

    //         // 🔥 DUPLICATE CHECK
    //         let duplicate = false;
    //         $("#selectedMedicineList tr").each(function () {
    //             let existingName = $(this).find("td:eq(1)").text().trim();
    //             if (existingName === pname) {
    //                 duplicate = true;
    //             }
    //         });

    //         if (duplicate) {
    //             alert("❌ This product is already selected!");
    //             return; // stop executing
    //         }

    //         // If not duplicate → allow selection
    //         $("#productSearch").val(selectedProduct.name);
    //         $("#price").val(selectedProduct.cp);
    //         $("#quantity").focus();
    //     }
    // }

});

function highlightRow() {
    let rows = $("#tableBodyRight tr");
    rows.removeClass("selected-row");

    if (currentIndex >= 0 && currentIndex < rows.length) {
        let row = $(rows[currentIndex]);
        row.addClass("selected-row");
        row[0].scrollIntoView({ behavior: "smooth", block: "center" });
    }
}

// function show_existing_feedback() {
$(document).on('click', '.addToBtnFeedback', function () {
    const reg_no = $(this).data('regno');

    console.log("reg_no-For-Feedback>>: ",reg_no);
    // alert(reg_no);

    // if (!reg_no) {
    //     alert('Invalid registration number');
    //     return;
    // }

    $.ajax({
        url: '/get-communication-feedback-existing-list/',
        type: 'GET',
        data: { reg_no: reg_no },
        dataType: 'json',
        success: function(response) {
            $('#tableBodyRightFeedbackExisting').empty(); // ✅ clear table
            const tbody = $('#tableBodyRightFeedbackExisting');

            // Expect response.data or response.data_feedback_type
            const dataList = response.data || response.communication_feedback_existing_list || [];

            // if (dataList.length === 0) {
            //     allLoaded = true;
            //     if (offset === 0) {
            //         tbody.html('<tr><td colspan="8" class="text-center">No data found</td></tr>');
            //     }
            //     return;
            // }

            $.each(dataList, function(index, item) {
                const row = `
                    <tr class="class-row"
                        data-id="${item.id}"
                        data-feedbacktype="${item.feedback}">
                        <td>${item.sl}</td>
                        <td>${item.added_at}</td>
                        <td>${item.feedback}</td>
                        <td>${item.comment}</td>
                        <td>
                            <button type="button" class="btn btn-sm btn-success removeBtnFeedback" data-id="${item.id}">Add</button>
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

});

// window.show_existing_feedback = show_existing_feedback;  // ✅ make it global

function loadExistingFeedback(reg_no) {

    if (!reg_no) {
        alert('Invalid registration number');
        return;
    }

    $.ajax({
        url: '/get-communication-feedback-existing-list/',
        type: 'GET',
        data: { reg_no: reg_no },
        dataType: 'json',
        success: function(response) {
            $('#tableBodyRightFeedbackExisting').empty(); // ✅ clear table
            const tbody = $('#tableBodyRightFeedbackExisting');

            // Expect response.data or response.data_feedback_type
            const dataList = response.data || response.communication_feedback_existing_list || [];

            // if (dataList.length === 0) {
            //     allLoaded = true;
            //     if (offset === 0) {
            //         tbody.html('<tr><td colspan="8" class="text-center">No data found</td></tr>');
            //     }
            //     return;
            // }

            $.each(dataList, function(index, item) {
                const row = `
                    <tr class="class-row"
                        data-id="${item.id}"
                        data-feedbacktype="${item.feedback}">
                        <td>${item.sl}</td>
                        <td>${item.id}</td>
                        <td>${item.added_at}</td>
                        <td>${item.feedback}</td>
                        <td>${item.comment}</td>
                        <td>
                            <button type="button" class="btn btn-sm btn-danger removeBtnFeedbackExist" data-id="${item.id}">X</button>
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