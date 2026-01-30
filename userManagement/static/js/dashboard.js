document.addEventListener('DOMContentLoaded', function () {
    const roleLinks = document.querySelectorAll('#roleSubmenu .nav-link');
    const dynamicContent = document.getElementById('dynamicContent');

    // Get CSRF token
    const csrftoken = document.querySelector('[name=csrfmiddlewaretoken]').value;

    // Store creator info
    let creatorInfo = {
        name: "",
        username: "",
        role: "",
        share: 0,
        matchCommission: 0,
        sessionCommission: 0,
        commissionType: "Bet By Bet"
    };

    // Fetch logged-in creator profile
    fetch("/api/create-user/", { method: "GET" })
        .then(res => res.json())
        .then(data => {
            creatorInfo.name = data.creator_name || data.creator_username || "Creator";
            creatorInfo.username = data.creator_username || "creator";
            creatorInfo.role = data.creator_role || "";
            creatorInfo.share = data.creator_share || 0;
            creatorInfo.matchCommission = data.creator_match_commission || 0;
            creatorInfo.sessionCommission = data.creator_session_commission || 0;
            // Commission type mapping
            creatorInfo.commissionType = ["Bet By Bet", "No Commission"].includes(data.creator_commission_type)
                ? data.creator_commission_type
                : "Bet By Bet";
        })
        .catch(err => console.error("Failed to fetch creator info:", err));

    // Attach click events to downline roles
    roleLinks.forEach(link => {
        link.addEventListener('click', function (e) {
            e.preventDefault();
            const roleName = this.textContent.trim();

            // Show "Create User" button
            dynamicContent.innerHTML = `
                <h3>Create User for "${roleName}"</h3>
                <button id="createUserBtn" class="btn btn-primary mb-3">Create User</button>
                <div id="createUserFormContainer"></div>
            `;

            document.getElementById('createUserBtn').addEventListener('click', () => {
                const formContainer = document.getElementById('createUserFormContainer');

                // Render the form
                formContainer.innerHTML = `
                    <form id="createUserForm">
                        <!-- Top Section: Basic Info -->
                        <div class="row mb-3">
                            <div class="col-md-6">
    <label for="username" class="form-label">Username</label>
    <input type="text" class="form-control" id="username" name="username" readonly>
</div>

                            <div class="col-md-6">
                                <label for="role" class="form-label">Role</label>
                                <input type="text" class="form-control" id="role" name="role" value="${roleName}" readonly>
                            </div>
                        </div>

                        <div class="row mb-3">
                            <div class="col-md-6">
                                <label for="name" class="form-label">Name</label>
                                <input type="text" class="form-control" id="name" name="name">
                            </div>
                            <div class="col-md-6">
                                <label for="coins" class="form-label">Coins</label>
                                <input type="number" class="form-control" id="coins" name="coins" value="0" required>
                            </div>
                        </div>

                        <div class="row mb-4">
                            <div class="col-md-6">
                                <label for="password" class="form-label">Password</label>
                                <input type="password" class="form-control" id="password" name="password" required>
                            </div>
                            <div class="col-md-6">
                                <label for="reference" class="form-label">Reference</label>
                                <input type="text" class="form-control" id="reference" name="reference">
                            </div>
                        </div>

                        <!-- Divider -->
                        <h2 class="mb-3">${creatorInfo.name} Match Share And Commission</h2>

                        <!-- Commission Section (read-only creator info on left, editable user info on right) -->
                        <div class="row mb-3">
                            <div class="col-md-6">
                                <label class="form-label">${creatorInfo.name} Match Share (%)</label>
                                <input type="number" class="form-control" value="${creatorInfo.share}" disabled>
                            </div>
                            <div class="col-md-6">
                                <label class="form-label">Match Share (%)</label>
                                <input type="number" class="form-control" name="shareUser" value="0">
                            </div>
                        </div>

                        <div class="row mb-3">
                            <div class="col-md-6">
                                <label class="form-label">${creatorInfo.name} Commission Type</label>
                                <input type="text" class="form-control" value="${creatorInfo.commissionType}" disabled>
                            </div>
                            <div class="col-md-6">
                                <label class="form-label">Commission Type</label>
                                <select class="form-select" name="commissionTypeUser">
                                    <option value="Bet By Bet">Bet By Bet</option>
                                    <option value="No Commission">No Commission</option>
                                </select>
                            </div>
                        </div>

                        <div class="row mb-3">
                            <div class="col-md-6">
                                <label class="form-label">${creatorInfo.name} Match Commission (%)</label>
                                <input type="number" class="form-control" value="${creatorInfo.matchCommission}" disabled>
                            </div>
                            <div class="col-md-6">
                                <label class="form-label">Match Commission (%)</label>
                                <input type="number" class="form-control" name="matchCommissionUser" value="0">
                            </div>
                        </div>

                        <div class="row mb-3">
                            <div class="col-md-6">
                                <label class="form-label">${creatorInfo.name} Session Commission (%)</label>
                                <input type="number" class="form-control" value="${creatorInfo.sessionCommission}" disabled>
                            </div>
                            <div class="col-md-6">
                                <label class="form-label">Session Commission (%)</label>
                                <input type="number" class="form-control" name="sessionCommissionUser" value="0">
                            </div>
                        </div>

                        <button type="submit" class="btn btn-success">Submit</button>
                    </form>
                `;
                // Fetch auto-generated username
                fetch('/api/generate-username/', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'X-CSRFToken': csrftoken
                    },
                    body: JSON.stringify({ role: roleName })
                })
                    .then(res => res.json())
                    .then(data => {
                        if (data.username) {
                            document.getElementById('username').value = data.username;
                        } else {
                            document.getElementById('username').value = "Error";
                        }
                    })
                    .catch(err => {
                        console.error(err);
                        document.getElementById('username').value = "Error";
                    });

                // Handle form submission via AJAX
                document.getElementById('createUserForm').addEventListener('submit', function (e) {
                    e.preventDefault();

                    const formData = {

                        password: this.password.value,
                        role: this.role.value,
                        name: this.name.value,
                        coins: parseInt(this.coins.value),
                        share: parseFloat(this.shareUser.value),
                        commissionType: this.commissionTypeUser.value,
                        matchCommission: parseFloat(this.matchCommissionUser.value),
                        sessionCommission: parseFloat(this.sessionCommissionUser.value),
                    };

                    fetch('/api/create-user/', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json',
                            'X-CSRFToken': csrftoken
                        },
                        body: JSON.stringify(formData)
                    })
                        .then(res => res.json())
                        .then(data => {
                            if (data.success) {
                                alert(data.success);
                                this.reset();
                            } else if (data.error) {
                                alert("Error: " + data.error);
                            }
                        })
                        .catch(err => {
                            console.error(err);
                            alert("An error occurred while creating the user.");
                        });
                });
            });
        });
    });
});
