
document.addEventListener("DOMContentLoaded", function() {
    const searchForm = document.getElementById("searchForm");
    const qrInput = document.getElementById("std_qr_regno1");

    searchForm.addEventListener("submit", function(e) {
        e.preventDefault();

        // alert("entered:", qrInput);

        let qr_regno = qrInput.value.trim();
        console.log("QR/RegNo entered:", qr_regno); // debug

        if (!qr_regno) {
            alert("Please enter a QR or Reg No.");
            return;
        }

        fetch(`/std_search/?std_qr_regno1=${encodeURIComponent(qr_regno)}`, {
            headers: { "X-Requested-With": "XMLHttpRequest" }
        })
        .then(response => response.json())
        .then(data => {
            console.log("AJAX response:", data); // debug
            if (data.status === "ok" && data.data.length > 0) {
                const staff = data.data[0];
                document.getElementById("uid").value = staff.sl || "";
                document.getElementById("name").value = staff.name || "";
                document.getElementById("mobile").value = staff.phone || "";
                document.getElementById("branch").value = staff.branch_name || "";
                document.getElementById("photo").src = `${data.MEDIA_URL}${staff.sl}.jpeg`;
                // document.getElementById("photo").src = staff.image
                //     // ? `${data.MEDIA_URL}${staff.image}`
                //     ? `${data.MEDIA_URL}${staff.sl}.jpeg`
                //     : "/media/none.jpg";
            } else {
                alert("No staff found.");
            }
        });
    });
});

