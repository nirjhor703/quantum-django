function AttendanceCount(item_count) {
    console.log("Event ID:", item_count.event_id);
    console.log("Selected Date:", item_count.date);
    $.ajax({
        url: '/attendance-count/',
        method: 'POST',
        data: {
            'event_id': item_count.event_id,
            'date': item_count.date,
            'csrfmiddlewaretoken': $('input[name=csrfmiddlewaretoken]').val()
        },
        success: function(response) {
            console.log("Response:", response.attendance_count_list);

            const data = response.attendance_count_list;
            const otherdata = response.attendance_other_count_list;
            

            // if (data.length === 0){
            //     return;
            // }

            // find each combination
            const male_grad = data.find(item => item.gender === 'Male' && item.qt_status === 'Graduate');
            const male_pro  = data.find(item => item.gender === 'Male' && item.qt_status === 'Pro-master');
            const female_grad = data.find(item => item.gender === 'Female' && item.qt_status === 'Graduate');
            const female_pro  = data.find(item => item.gender === 'Female' && item.qt_status === 'Pro-master');
            const other = otherdata.length > 0 ? otherdata[0] : null;
            
            // set values (use 0 if not found)
            $('#male_grad').text(male_grad ? male_grad.reg_count : 0);
            $('#male_pro').text(male_pro ? male_pro.reg_count : 0);
            $('#female_grad').text(female_grad ? female_grad.reg_count : 0);
            $('#female_pro').text(female_pro ? female_pro.reg_count : 0);
            $('#other').text(other ? other.other_count : 0);

            // totals
            const tot_male = (male_grad ? male_grad.reg_count : 0) + (male_pro ? male_pro.reg_count : 0);
            const tot_female = (female_grad ? female_grad.reg_count : 0) + (female_pro ? female_pro.reg_count : 0);
            const tot_other = (other ? other.other_count : 0);
            const tot = tot_male + tot_female + tot_other;

            $('#tot_male').text(tot_male);
            $('#tot_female').text(tot_female);
            $('#tot').text(tot);

        //     if (response.status === 'success') {
        //         alert(response.message);
        //     } else if (response.status === 'exists') {
        //         alert("⚠️ " + response.message);
        //     } else {
        //         alert("❌ Error: " + response.message);
        //     }
        },
        error: function(xhr, status, error) {
            alert("Server error: " + error);
        }
    });

}