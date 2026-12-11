// ---------- 1. Find the elements we need on the page ----------
const listEl = document.getElementById("list");
const searchInput = document.getElementById("search");
const statusFilter = document.getElementById("filter-status");
const typeFilter = document.getElementById("filter-type");
const sortSelect = document.getElementById("sort");

// ---------- 2. Load the stats and show them in the cards ----------
async function loadStats() {
  const response = await fetch("/applications/stats");
  const stats = await response.json();

  document.getElementById("stat-total").textContent = stats.total;
  document.getElementById("stat-applied").textContent = stats.by_status.applied;
  document.getElementById("stat-interview").textContent = stats.by_status.interview;
  document.getElementById("stat-offer").textContent = stats.by_status.offer;
  document.getElementById("stat-rate").textContent = stats.response_rate_percent + "%";
}

// ---------- 3. Load the applications (using the filters) ----------
async function loadApplications() {
  const params = new URLSearchParams({ limit: 100 });
  const search = searchInput.value.trim();
  if (search) params.set("search", search);
  if (statusFilter.value) params.set("status", statusFilter.value);
  if (typeFilter.value) params.set("opportunity_type", typeFilter.value);
  params.set("sort", sortSelect.value);
  const response = await fetch("/applications/?" + params);
  const applications = await response.json();
  showApplications(applications);
}

// ---------- 4. Put the cards on the page ----------
function showApplications(applications) {
  listEl.innerHTML = ""; // remove the old cards

  if (applications.length === 0) {
    listEl.innerHTML = '<p class="empty">No applications found.</p>';
    return;
  }

  for (const app of applications) {
    listEl.appendChild(createCard(app));
  }
}

// ---------- 5. Build ONE card ----------
function createCard(app) {
  const card = document.createElement("div");
  card.className = "app-item";

  // Top line: company name on the left, status badge on the right
  const head = document.createElement("div");
  head.className = "app-head";

  const company = document.createElement("h3");
  company.textContent = app.company;

  const badge = document.createElement("span");
  badge.className = "badge badge-" + app.status;
  badge.textContent = app.status;

  head.append(company, badge);

  // Second line: role and type
  const role = document.createElement("p");
  role.className = "app-role";
  role.textContent = app.role + " · " + app.opportunity_type;

  // Third line: location, date, notes and link (only the ones that exist)
  const meta = document.createElement("p");
  meta.className = "app-meta";

  const details = [];
  if (app.location) details.push("📍 " + app.location);
  if (app.applied_date) details.push("📅 " + app.applied_date);
  if (app.deadline) {
    const daysLeft = daysUntil(app.deadline);
    details.push("⏰ Apply by " + app.deadline);

    // Only warn if you haven't applied yet (still on the wishlist)
    if (app.status === "wishlist" && daysLeft < 0) {
      card.classList.add("overdue");
      details.push("❗ Deadline passed");
    } else if (app.status === "wishlist" && daysLeft <= 3) {
      card.classList.add("due-soon");
      details.push("⚠️ " + daysLeft + " day(s) left");
    }
  }
  if (app.notes) details.push("📝 " + app.notes);
  meta.textContent = details.join("   ");

  if (app.job_link && app.job_link.startsWith("http")) {
    const link = document.createElement("a");
    link.href = app.job_link;
    link.target = "_blank";
    link.textContent = "View job ↗";
    meta.append(" ", link);
  }

  card.append(head, role, meta);

    // ---------- Buttons: change status, edit, delete ----------
  const actions = document.createElement("div");
  actions.className = "app-actions";

  // A small dropdown to change the status quickly
  const statusSelect = document.createElement("select");
  for (const s of ["wishlist", "applied", "interview", "offer", "rejected"]) {
    const option = document.createElement("option");
    option.value = s;
    option.textContent = s[0].toUpperCase() + s.slice(1);
    statusSelect.appendChild(option);
  }
  statusSelect.value = app.status;
  statusSelect.addEventListener("change", () => changeStatus(app.id, statusSelect.value));

  const editBtn = document.createElement("button");
  editBtn.className = "small secondary";
  editBtn.textContent = "Edit";
  editBtn.addEventListener("click", () => startEdit(app));

  const deleteBtn = document.createElement("button");
  deleteBtn.className = "small danger";
  deleteBtn.textContent = "Delete";
  deleteBtn.addEventListener("click", () => deleteApplication(app.id, app.company));

  actions.append(statusSelect, editBtn, deleteBtn);
  card.append(actions);


  return card;
}

// ---------- 6. Reload the list when a filter changes ----------
searchInput.addEventListener("input", loadApplications);
statusFilter.addEventListener("change", loadApplications);
typeFilter.addEventListener("change", loadApplications);
sortSelect.addEventListener("change", loadApplications);

// ---------- 7. Load the stats and the list together ----------
function refresh() {
  loadStats();
  loadApplications();
}

refresh(); // runs once when the page opens

// ---------- 8. The form: add or edit ----------
const form = document.getElementById("app-form");
const formTitle = document.getElementById("form-title");
const formMessage = document.getElementById("form-message");
const submitBtn = document.getElementById("submit-btn");
const cancelBtn = document.getElementById("cancel-btn");

let editingId = null; // null = adding a new one, a number = editing that id

function showMessage(text, type) {
  formMessage.textContent = text;
  formMessage.className = "message " + type;
}

// Turn the form into an object like {company: "Google", role: "Intern", ...}
function readForm() {
  const data = {};
  for (const [name, value] of new FormData(form)) {
    const clean = value.trim();
    data[name] = clean === "" ? null : clean; // empty boxes become null
  }
  return data;
}

// Turn FastAPI's error answer into text a person can read
async function errorText(response) {
  const body = await response.json();
  if (Array.isArray(body.detail)) {
    return body.detail.map((e) => e.loc.at(-1) + ": " + e.msg).join(", ");
  }
  return body.detail || "Something went wrong";
}

// Put the form back to "Add" mode
function resetForm() {
  form.reset();
  editingId = null;
  formTitle.textContent = "Add an application";
  submitBtn.textContent = "Add application";
  cancelBtn.hidden = true;
  showMessage("", "");
}

cancelBtn.addEventListener("click", resetForm);

// When the form is submitted: POST (add) or PATCH (edit)
form.addEventListener("submit", async (event) => {
  event.preventDefault(); // stop the browser from reloading the page

  const url = editingId ? "/applications/" + editingId : "/applications/";
  const method = editingId ? "PATCH" : "POST";

  const response = await fetch(url, {
    method: method,
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(readForm()),
  });

  if (!response.ok) {
    showMessage(await errorText(response), "error");
    return;
  }

  const wasEditing = editingId !== null;
  resetForm();
  showMessage(wasEditing ? "Application updated ✔" : "Application added ✔", "success");
  refresh();
});

// ---------- 9. Edit: copy an application into the form ----------
function startEdit(app) {
  editingId = app.id;
  for (const field of form.elements) {
    if (field.name) field.value = app[field.name] ?? "";
  }
  formTitle.textContent = "Edit: " + app.company;
  submitBtn.textContent = "Save changes";
  cancelBtn.hidden = false;
  showMessage("", "");
  form.scrollIntoView({ behavior: "smooth" });
}

// ---------- 10. Change only the status ----------
async function changeStatus(id, newStatus) {
  await fetch("/applications/" + id, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ status: newStatus }),
  });
  refresh();
}

// ---------- 11. Delete (after asking first) ----------
async function deleteApplication(id, company) {
  if (!confirm("Delete the application for " + company + "?")) return;
  await fetch("/applications/" + id, { method: "DELETE" });
  if (editingId === id) resetForm();
  refresh();
}

// ---------- 12. How many days from today until a date like "2026-12-13" ----------
function daysUntil(dateText) {
  const today = new Date();
  today.setHours(0, 0, 0, 0);                       // midnight today
  const target = new Date(dateText + "T00:00:00");  // midnight on that date
  return Math.round((target - today) / 86400000);   // 86400000 ms = 1 day
}