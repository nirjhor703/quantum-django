
    $(document).ready(function(){

        $('#searchBtn').click(function(e) {
            e.preventDefault();   // stop the page from reloading
            // var event_id = $(this).val();
            var event_id = $('#event').val();
            var qr = $('#std_qr_regno2').val().trim();
            const selectedDate = document.getElementById('att_date').value;
            console.log("EVENT ID:>>>>>>>",event_id);
            console.log("QR / REGNO:>>>>>>>",qr);
            if (!qr) {
                alert("Please enter a QR or Reg No.");
                $('#std_qr_regno2').val('').focus();
                $('#cardRegNo2, #cardName, #cardPhone, #cardQtStatus, #cardBranch').text('---');
                $('#cardPhoto').attr('src', '/media/none.jpg');
                return;
            }
            $.ajax({
                // url: "{% url 'attendance_new' %}",
                url: attendanceUrl,
                method: "GET",
                data: {
                    "event": event_id,                    // 🔥 Must match the key name in Django: request.GET.get("event")
                    "std_qr_regno2": qr                   // 🔥 Must match the key name in Django: request.GET.get("event")
                },
                success: function(data) {    
                    if (data.event_tag_list.length > 0) {  
                        const user = data.event_tag_list[0];  // take the first record

                        $('#cardName').text(user.u_name);
                        $('#cardRegNo2').text(user.reg_no);
                        $('#cardPhone').text(user.phone);
                        $('#cardQtStatus').text(user.qt_status);
                        $('#cardBranch').text(user.branch);
                        // $('#cardPhoto').attr('src', `/media/${data.id}.jpeg`);
                        const img = document.getElementById("cardPhoto");
                        img.onerror = () => { img.src = "/media/none.jpg"; };
                        // img.src = `/media/${data.id}.jpeg`;
                        img.src = `/media/${user.sl}.jpeg`;
                        
                        const item = {
                            event_id: event_id,
                            reg_no: qr,
                            date: selectedDate
                        };
                        saveAttendance(item);
                    } 
                    else {                        
                        $('#cardRegNo2, #cardName, #cardPhone, #cardQtStatus, #cardBranch').text('--00--');
                        $('#cardPhoto').attr('src', '/media/none.jpg');
                               
                        if ($('#std_qr_regno2').val().toLowerCase().startsWith('http')) {
                            const item_temp = {
                                event_id: event_id,
                                qr_url: qr,
                                date: selectedDate
                            };
                            saveAttendanceTemp(item_temp);          
                        }
                        else {
                            $('#cardMsg')
                                .text("Participant not in the list !!")
                                .removeClass()
                                .css({
                                    'background-color': 'red',
                                    'color': 'white',
                                    'padding': '10px',
                                    'border-radius': '6px'
                                });  
                        }

                    }
                    $('#std_qr_regno2').val('').focus();

                }                
            });
        })



    });

