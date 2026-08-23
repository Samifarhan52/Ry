/* ==========================================================================
   RHYTHMS COLLEGE OF FINE ARTS - ADMIN CMS JAVASCRIPT ENGINE
   ========================================================================== */

document.addEventListener('DOMContentLoaded', () => {
  loadAdminStats();
  initAdminAuth();
  initAdminModals();
  initAdminForms();
});

function togglePasswordView(inputId, eyeId) {
  const input = document.getElementById(inputId);
  const eye = document.getElementById(eyeId);
  if (input.type === 'password') {
    input.type = 'text';
    eye.className = 'fas fa-eye-slash password-toggle-eye';
  } else {
    input.type = 'password';
    eye.className = 'fas fa-eye password-toggle-eye';
  }
}

/* 2-SECOND AUTO-DISMISS TOAST */
function showToast(message, type = 'info') {
  const container = document.getElementById('toastContainer');
  if (!container) return;

  const toast = document.createElement('div');
  toast.className = `toast ${type}`;
  toast.innerText = message;

  container.appendChild(toast);
  setTimeout(() => toast.classList.add('show'), 30);

  // Strictly dismiss in 2 SECONDS (2000ms)
  setTimeout(() => {
    toast.classList.remove('show');
    setTimeout(() => toast.remove(), 300);
  }, 2000);
}

function initAdminAuth() {
  const forgotForm = document.getElementById('forgotPassForm');
  if (forgotForm) {
    forgotForm.addEventListener('submit', async (e) => {
      e.preventDefault();
      const q1 = document.getElementById('q1Input').value.trim();
      const q2 = document.getElementById('q2Input').value.trim();

      try {
        const res = await fetch('/admin/api/forgot-password', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ q1, q2 })
        });
        const data = await res.json();
        if (res.ok) {
          showToast(data.message, 'success');
          document.getElementById('forgotPassModal').classList.remove('active');
          loadAdminStats();
          setTimeout(() => openModal('changePassModal'), 500);
        } else {
          showToast(data.message, 'error');
        }
      } catch (err) {
        showToast("Security verification error.", 'error');
      }
    });
  }

  const changePassForm = document.getElementById('changePassForm');
  if (changePassForm) {
    changePassForm.addEventListener('submit', async (e) => {
      e.preventDefault();
      const new_password = document.getElementById('newPassVal').value.trim();
      try {
        const res = await fetch('/admin/api/change-password', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ new_password })
        });
        const data = await res.json();
        if (res.ok) {
          showToast(data.message, 'success');
          document.getElementById('changePassModal').classList.remove('active');
        } else {
          showToast(data.message, 'error');
        }
      } catch (err) {
        showToast("Error updating password.", 'error');
      }
    });
  }
}

function adminLogout() {
  fetch('/admin/logout', { method: 'POST' }).then(() => {
    showToast("Logged out of Admin CMS", 'info');
    setTimeout(() => {
      window.location.href = '/login';
    }, 500);
  });
}

function switchAdminTab(tabName, el) {
  document.querySelectorAll('.admin-nav-item').forEach(item => item.classList.remove('active'));
  if (el && el.closest('.admin-nav-item')) el.closest('.admin-nav-item').classList.add('active');

  const tabs = ['overview', 'applications', 'students', 'faculty', 'courses', 'branches', 'certificates', 'logs'];
  tabs.forEach(t => {
    const tabEl = document.getElementById(`adminTab-${t}`);
    if (tabEl) tabEl.style.display = t === tabName ? 'block' : 'none';
  });

  const titles = {
    'overview': 'Dashboard Overview',
    'applications': 'Applicant Management & Seat Allocation',
    'students': 'Enrolled Students Database',
    'faculty': 'Faculty Directory & Credentials',
    'courses': 'Manage Live Courses',
    'branches': 'Manage Live Branches',
    'certificates': 'Certificate Registry',
    'logs': 'System Audit Trail'
  };

  document.getElementById('adminTabTitle').innerText = titles[tabName] || 'Dashboard Overview';
}

async function loadAdminStats() {
  try {
    const res = await fetch('/admin/api/stats');
    const data = await res.json();

    if (data.status === 'success') {
      const stats = data.stats;
      document.getElementById('statApplications').innerText = stats.applications_count;
      document.getElementById('statStudents').innerText = stats.students_count;
      document.getElementById('statFaculty').innerText = stats.faculty_count;
      document.getElementById('statCourses').innerText = stats.courses_count;
      document.getElementById('statBranches').innerText = stats.branches_count;

      // Populate Audit Logs
      const logsBody = document.getElementById('overviewLogsBody');
      const auditBody = document.getElementById('auditLogsTableBody');
      let logsHtml = '';
      data.logs.forEach(log => {
        logsHtml += `<tr><td>${log.timestamp}</td><td>${log.action}</td><td><span style="color: #FFB300;">${log.user}</span></td></tr>`;
      });
      if (logsBody) logsBody.innerHTML = logsHtml;
      if (auditBody) auditBody.innerHTML = logsHtml;

      // Populate Applicants Table with Action Controls
      const appsBody = document.getElementById('applicationsTableBody');
      if (appsBody) {
        let appsHtml = '';
        window.adminLatestApps = data.applications;
        data.applications.forEach(a => {
          let statusBadge = `<span style="background: rgba(255,179,0,0.15); color: #FFB300; padding: 0.2rem 0.5rem; border-radius: 4px; font-weight:700;">${a.status}</span>`;
          if (a.status === 'Confirmed') statusBadge = `<span style="background: rgba(16,185,129,0.15); color: #10B981; padding: 0.2rem 0.5rem; border-radius: 4px; font-weight:700;">Confirmed</span>`;
          if (a.status === 'Cancelled') statusBadge = `<span style="background: rgba(239,68,68,0.15); color: #EF4444; padding: 0.2rem 0.5rem; border-radius: 4px; font-weight:700;">Cancelled</span>`;

          appsHtml += `
            <tr>
              <td><strong style="color: #FFB300;">${a.id}</strong><br><small style="color:#94A3B8;">Pass: ${a.temp_password}</small></td>
              <td>
                <div style="display:flex; align-items:center; gap:0.6rem;">
                  <img src="${a.avatar || '/static/images/logo.jpg'}" style="width:32px; height:32px; border-radius:50%; object-fit:cover; border:1px solid #FFB300;">
                  <div><strong>${a.name}</strong><br><small style="color:#94A3B8;">${a.email}</small></div>
                </div>
              </td>
              <td>${a.course}<br><small style="color:#94A3B8;">Center: ${a.branch}</small></td>
              <td>${statusBadge}</td>
              <td>
                <button class="btn-action-sm btn-confirm-seat" style="background:#3B82F6;" onclick="inspectApplicant('${a.id}')"><i class="fas fa-search-plus"></i> Inspect & Docs</button>
                <button class="btn-action-sm btn-pending-seat" onclick="openSendApplicantMsgModal('${a.id}')"><i class="fas fa-envelope"></i> Send Note</button>
                <button class="btn-action-sm btn-confirm-seat" onclick="updateApplicantStatus('${a.id}', 'confirm')"><i class="fas fa-check-circle"></i> Confirm</button>
                <button class="btn-action-sm btn-cancel-seat" onclick="updateApplicantStatus('${a.id}', 'cancel')"><i class="fas fa-times-circle"></i> Cancel</button>
              </td>
            </tr>`;
        });
        appsBody.innerHTML = appsHtml || '<tr><td colspan="5">No applicant records found.</td></tr>';
      }

      // Populate Students Table
      const stdBody = document.getElementById('studentsTableBody');
      if (stdBody) {
        let stdHtml = '';
        data.students.forEach(s => {
          stdHtml += `
            <tr>
              <td><strong style="color: #10B981;">${s.id}</strong></td>
              <td>${s.applicant_id}</td>
              <td><strong>${s.name}</strong><br><small style="color:#94A3B8;">${s.email}</small></td>
              <td>${s.course}</td>
              <td>${s.branch}</td>
              <td><strong style="color:#10B981;">${s.attendance}</strong></td>
              <td>${s.fee_status}</td>
            </tr>`;
        });
        stdBody.innerHTML = stdHtml || '<tr><td colspan="7">No enrolled students yet. Confirm an applicant seat above!</td></tr>';
      }

      // Populate Faculty Table
      const facBody = document.getElementById('facultyTableBody');
      if (facBody) {
        let facHtml = '';
        data.faculty.forEach(f => {
          facHtml += `
            <tr>
              <td><strong style="color: #FFB300;">${f.id}</strong></td>
              <td><strong>${f.name}</strong></td>
              <td>${f.dept}</td>
              <td>${f.email}</td>
              <td><code>${f.password}</code></td>
            </tr>`;
        });
        facBody.innerHTML = facHtml;
      }

      // Populate Courses Table
      const coursesBody = document.getElementById('coursesTableBody');
      if (coursesBody) {
        let coursesHtml = '';
        data.courses.forEach(c => {
          coursesHtml += `
            <tr>
              <td>#${c.id}</td>
              <td><strong>${c.name}</strong></td>
              <td><span style="text-transform: capitalize;">${c.category}</span></td>
              <td>${c.level}</td>
              <td>
                <button class="btn btn-outline" style="padding: 0.25rem 0.6rem; font-size: 0.75rem; border-color: #EF4444; color: #EF4444;" onclick="deleteCourse(${c.id})">
                  <i class="fas fa-trash"></i> Delete
                </button>
              </td>
            </tr>`;
        });
        coursesBody.innerHTML = coursesHtml;
      }

      // Populate Branches Table
      const branchesBody = document.getElementById('branchesTableBody');
      if (branchesBody) {
        let branchesHtml = '';
        data.branches.forEach(b => {
          branchesHtml += `
            <tr>
              <td><strong>${b.name}</strong></td>
              <td>${b.address}</td>
              <td>${b.phone}</td>
              <td>
                <button class="btn btn-outline" style="padding: 0.25rem 0.6rem; font-size: 0.75rem; border-color: #EF4444; color: #EF4444;" onclick="deleteBranch('${b.id}')">
                  <i class="fas fa-trash"></i> Delete
                </button>
              </td>
            </tr>`;
        });
        branchesBody.innerHTML = branchesHtml;
      }

      // Populate Certificates Table
      const certsBody = document.getElementById('certificatesTableBody');
      if (certsBody) {
        let certsHtml = '';
        Object.keys(data.certificates).forEach(code => {
          const cert = data.certificates[code];
          certsHtml += `
            <tr>
              <td><strong style="color: #10B981;">${code}</strong></td>
              <td>${cert.student}</td>
              <td>${cert.course}</td>
              <td>${cert.grade}</td>
            </tr>`;
        });
        certsBody.innerHTML = certsHtml;
      }
    }
  } catch (err) {
    console.error("Error loading stats:", err);
  }
}

/* APPLICANT SEAT STATUS ACTION */
async function updateApplicantStatus(appId, action) {
  try {
    const res = await fetch('/admin/api/applicant/update-status', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ applicant_id: appId, action })
    });
    const data = await res.json();
    if (res.ok) {
      showToast(data.message, 'success');
      loadAdminStats();
    } else {
      showToast(data.message, 'error');
    }
  } catch (err) {
    showToast("Error updating seat status.", 'error');
  }
}

async function deleteCourse(cid) {
  if (!confirm("Are you sure you want to delete this course?")) return;
  try {
    const res = await fetch(`/admin/api/course/delete/${cid}`, { method: 'POST' });
    const data = await res.json();
    showToast(data.message, 'success');
    loadAdminStats();
  } catch (err) {
    showToast("Error deleting course", 'error');
  }
}

async function deleteBranch(bid) {
  if (!confirm("Are you sure you want to delete this branch?")) return;
  try {
    const res = await fetch(`/admin/api/branch/delete/${bid}`, { method: 'POST' });
    const data = await res.json();
    showToast(data.message, 'success');
    loadAdminStats();
  } catch (err) {
    showToast("Error deleting branch", 'error');
  }
}

function initAdminModals() {
  document.querySelectorAll('.modal-close').forEach(btn => {
    btn.addEventListener('click', () => {
      document.querySelectorAll('.modal-backdrop').forEach(mb => mb.classList.remove('active'));
    });
  });
}

function openModal(modalId) {
  const modal = document.getElementById(modalId);
  if (modal) modal.classList.add('active');
}

function initAdminForms() {
  /* Add Faculty Form */
  const facForm = document.getElementById('addFacultyForm');
  if (facForm) {
    facForm.addEventListener('submit', async (e) => {
      e.preventDefault();
      const payload = {
        name: facForm.querySelector('[name="name"]').value,
        dept: facForm.querySelector('[name="dept"]').value,
        password: facForm.querySelector('[name="password"]').value
      };
      try {
        const res = await fetch('/admin/api/faculty/create', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(payload)
        });
        const data = await res.json();
        showToast(data.message, 'success');
        document.getElementById('addFacultyModal').classList.remove('active');
        facForm.reset();
        loadAdminStats();
      } catch (err) {
        showToast("Error creating faculty account.", 'error');
      }
    });
  }

  /* Add Course Form */
  const courseForm = document.getElementById('addCourseForm');
  if (courseForm) {
    courseForm.addEventListener('submit', async (e) => {
      e.preventDefault();
      const payload = {
        name: courseForm.querySelector('[name="name"]').value,
        category: courseForm.querySelector('[name="category"]').value,
        level: courseForm.querySelector('[name="level"]').value,
        certification: courseForm.querySelector('[name="certification"]').value,
        description: courseForm.querySelector('[name="description"]').value
      };
      try {
        const res = await fetch('/admin/api/course/add', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(payload)
        });
        const data = await res.json();
        showToast(data.message, 'success');
        document.getElementById('addCourseModal').classList.remove('active');
        courseForm.reset();
        loadAdminStats();
      } catch (err) {
        showToast("Error adding course.", 'error');
      }
    });
  }

  /* Add Branch Form */
  const branchForm = document.getElementById('addBranchForm');
  if (branchForm) {
    branchForm.addEventListener('submit', async (e) => {
      e.preventDefault();
      const payload = {
        name: branchForm.querySelector('[name="name"]').value,
        address: branchForm.querySelector('[name="address"]').value,
        phone: branchForm.querySelector('[name="phone"]').value,
        email: branchForm.querySelector('[name="email"]').value
      };
      try {
        const res = await fetch('/admin/api/branch/add', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(payload)
        });
        const data = await res.json();
        showToast(data.message, 'success');
        document.getElementById('addBranchModal').classList.remove('active');
        branchForm.reset();
        loadAdminStats();
      } catch (err) {
        showToast("Error adding branch.", 'error');
      }
    });
  }

  /* Add Certificate Form */
  const certForm = document.getElementById('addCertForm');
  if (certForm) {
    certForm.addEventListener('submit', async (e) => {
      e.preventDefault();
      const payload = {
        cert_code: certForm.querySelector('[name="cert_code"]').value,
        student: certForm.querySelector('[name="student"]').value,
        course: certForm.querySelector('[name="course"]').value,
        grade: certForm.querySelector('[name="grade"]').value
      };
      try {
        const res = await fetch('/admin/api/certificate/add', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(payload)
        });
        const data = await res.json();
        showToast(data.message, 'success');
        document.getElementById('addCertModal').classList.remove('active');
        certForm.reset();
        loadAdminStats();
      } catch (err) {
        showToast("Error adding certificate.", 'error');
      }
    });
  }

  /* Send Direct Note / Message to Applicant */
  const msgForm = document.getElementById('sendApplicantMsgForm');
  if (msgForm) {
    msgForm.addEventListener('submit', async (e) => {
      e.preventDefault();
      const applicant_id = document.getElementById('msgTargetAppID').value;
      const message = document.getElementById('msgContentText').value.trim();

      try {
        const res = await fetch('/admin/api/applicant/send-message', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ applicant_id, message })
        });
        const data = await res.json();
        if (res.ok) {
          showToast(data.message, 'success');
          document.getElementById('sendApplicantMsgModal').classList.remove('active');
          msgForm.reset();
          loadAdminStats();
        } else {
          showToast(data.message, 'error');
        }
      } catch (err) {
        showToast("Error sending message.", 'error');
      }
    });
  }
}

function inspectApplicant(appId) {
  const apps = window.adminLatestApps || [];
  const a = apps.find(x => x.id === appId);
  if (!a) return;

  document.getElementById('inspectAvatarImg').src = a.avatar || '/static/images/logo.jpg';
  document.getElementById('inspectName').innerText = a.name;
  document.getElementById('inspectID').innerText = `${a.id} • Status: ${a.status}`;

  let notesHtml = '';
  (a.admin_notes || []).forEach(n => {
    notesHtml += `<div style="background:#0F172A; padding:0.6rem 0.8rem; border-radius:6px; margin-top:0.4rem; border:1px solid #334155;"><strong>${n.sender}</strong> (${n.timestamp}): ${n.text}</div>`;
  });

  document.getElementById('inspectBodyBox').innerHTML = `
    <div><strong>Date of Birth:</strong> ${a.dob || '2005-04-12'}</div>
    <div><strong>Parent/Guardian:</strong> ${a.guardian || 'Parent'}</div>
    <div><strong>Contact:</strong> ${a.phone} | ${a.email}</div>
    <div><strong>Discipline & Center:</strong> ${a.course} (${a.branch})</div>
    <div><strong>Identity Proof:</strong> <span style="color:#FFB300;">${a.id_proof || 'Aadhaar Card'}</span></div>
    <div><strong>Music/Academic Cert:</strong> ${a.cert_doc || 'Trinity Marksheet'}</div>
    <div style="margin-top:1rem;"><strong>Office Communication History:</strong> ${notesHtml || 'No messages yet.'}</div>
  `;

  document.getElementById('inspectMsgBtn').onclick = () => {
    document.getElementById('inspectApplicantModal').classList.remove('active');
    openSendApplicantMsgModal(a.id);
  };

  document.getElementById('inspectConfirmBtn').onclick = () => {
    document.getElementById('inspectApplicantModal').classList.remove('active');
    updateApplicantStatus(a.id, 'confirm');
  };

  openModal('inspectApplicantModal');
}

function openSendApplicantMsgModal(appId) {
  document.getElementById('msgTargetAppID').value = appId;
  document.getElementById('msgTargetAppDisplay').value = appId;
  openModal('sendApplicantMsgModal');
}
