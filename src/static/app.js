document.addEventListener("DOMContentLoaded", () => {
  const activitiesList = document.getElementById("activities-list");
  const activitySelect = document.getElementById("activity");
  const signupForm = document.getElementById("signup-form");
  const submitButton = signupForm.querySelector('button[type="submit"]');
  const messageDiv = document.getElementById("message");
  const previewDiv = document.getElementById("activity-preview");

  let activitiesData = {};
  let isSubmitting = false;

  function showMessage(type, text) {
    messageDiv.textContent = text;
    messageDiv.className = type;
    messageDiv.classList.remove("hidden");
  }

  function sanitizeHtml(value) {
    return String(value)
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;")
      .replaceAll('"', "&quot;")
      .replaceAll("'", "&#39;");
  }

  // Function to render a preview of the selected activity
  function renderPreview(activityName) {
    // Hide preview if no activity is selected or activity data doesn't exist
    if (!activityName || !activitiesData[activityName]) {
      previewDiv.classList.add("hidden");
      previewDiv.innerHTML = "";
      return;
    }

    // Get the selected activity details
    const selected = activitiesData[activityName];
    
    // Determine availability text based on whether activity is full
    const availabilityText = selected.is_full
      ? "No open spots"
      : `${selected.spots_left} spots remaining`;

    // Populate preview div with activity details
    previewDiv.innerHTML = `
      <strong>${activityName}</strong>
      <p>${selected.description}</p>
      <p><strong>When:</strong> ${selected.schedule}</p>
      <p><strong>Where:</strong> ${selected.location}</p>
      <p><strong>Mentor:</strong> ${selected.mentor}</p>
      <p><strong>Availability:</strong> ${availabilityText}</p>
    `;

    // Show the preview div
    previewDiv.classList.remove("hidden");
  }

  // Function to fetch activities from API
  async function fetchActivities() {
    try {
      const response = await fetch("/activities");
      if (!response.ok) {
        throw new Error(`Failed to fetch activities: ${response.status}`);
      }
      activitiesData = await response.json();

      // Clear loading message
      activitiesList.innerHTML = "";
      activitySelect.innerHTML = '<option value="">Select activity</option>';

      // Populate activities list
      Object.entries(activitiesData).forEach(([name, details]) => {
        const activityCard = document.createElement("div");
        activityCard.className = "activity-card";

        const badgeClass = details.is_full ? "badge badge-full" : "badge badge-open";
        const badgeText = details.is_full ? "Full" : `${details.spots_left} spots`;
        const participants = Array.isArray(details.participants) ? details.participants : [];
        const participantsMarkup = participants.length
          ? participants
              .map((participant) => {
                const safeParticipant = sanitizeHtml(participant);
                return `
                  <li class="participant-item">
                    <span class="participant-email" title="${safeParticipant}">${safeParticipant}</span>
                    <button
                      type="button"
                      class="participant-delete"
                      data-activity="${encodeURIComponent(name)}"
                      data-email="${encodeURIComponent(participant)}"
                      aria-label="Unregister ${safeParticipant}"
                      title="Unregister participant"
                    >
                      <span aria-hidden="true">x</span>
                    </button>
                  </li>
                `;
              })
              .join("")
          : "<li class=\"participant-empty\">No participants yet</li>";

        activityCard.innerHTML = `
          <div class="activity-title">
            <h3>${name}</h3>
            <span class="${badgeClass}">${badgeText}</span>
          </div>
          <p>${details.description}</p>
          <p class="activity-meta"><strong>Schedule:</strong> ${details.schedule}</p>
          <p class="activity-meta"><strong>Location:</strong> ${details.location}</p>
          <p class="activity-meta"><strong>Mentor:</strong> ${details.mentor}</p>
          <div class="participants-block">
            <p class="participants-title">Participants (${participants.length})</p>
            <ul class="participants-list">
              ${participantsMarkup}
            </ul>
          </div>
        `;

        activitiesList.appendChild(activityCard);

        // Add option to select dropdown
        const option = document.createElement("option");
        option.value = name;
        option.textContent = details.is_full ? `${name} (Full)` : name;
        option.disabled = details.is_full;
        activitySelect.appendChild(option);
      });

      renderPreview(activitySelect.value);
    } catch (error) {
      activitiesList.innerHTML = "<p>Failed to load activities. Please try again later.</p>";
      console.error("Error fetching activities:", error);
    }
  }

  activitySelect.addEventListener("change", () => {
    renderPreview(activitySelect.value);
  });

  activitiesList.addEventListener("click", async (event) => {
    const deleteButton = event.target.closest(".participant-delete");
    if (!deleteButton) {
      return;
    }

    const encodedActivity = deleteButton.dataset.activity;
    const encodedEmail = deleteButton.dataset.email;

    if (!encodedActivity || !encodedEmail) {
      showMessage("error", "Unable to remove participant due to missing details.");
      return;
    }

    const activityName = decodeURIComponent(encodedActivity);
    const participantEmail = decodeURIComponent(encodedEmail);

    const confirmed = window.confirm(`Unregister ${participantEmail} from ${activityName}?`);
    if (!confirmed) {
      return;
    }

    deleteButton.disabled = true;

    try {
      const response = await fetch(
        `/activities/${encodeURIComponent(activityName)}/participants/${encodeURIComponent(participantEmail)}`,
        { method: "DELETE" }
      );
      const result = await response.json();

      if (!response.ok) {
        showMessage("error", result.detail || "Failed to unregister participant.");
        return;
      }

      showMessage("success", result.message || "Participant unregistered.");
      await fetchActivities();
    } catch (error) {
      showMessage("error", "Failed to unregister participant. Please try again.");
      console.error("Error unregistering participant:", error);
    } finally {
      setTimeout(() => {
        messageDiv.classList.add("hidden");
      }, 5000);
    }
  });

  // Handle form submission
  signupForm.addEventListener("submit", async (event) => {
    event.preventDefault();

    if (isSubmitting) {
      return;
    }

    const studentName = document.getElementById("student-name").value.trim();
    const email = document.getElementById("email").value;
    const gradeLevel = document.getElementById("grade-level").value;
    const activity = document.getElementById("activity").value;
    const goals = document.getElementById("goals").value.trim();
    const guardianConsent = document.getElementById("guardian-consent").checked;

    if (!activity) {
      showMessage("error", "Please choose an activity before submitting.");
      return;
    }

    isSubmitting = true;
    if (submitButton) {
      submitButton.disabled = true;
    }

    try {
      const response = await fetch(`/activities/${encodeURIComponent(activity)}/signup`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          student_name: studentName,
          email,
          grade_level: gradeLevel,
          goals,
          guardian_consent: guardianConsent,
        }),
      });

      const result = await response.json();

      if (response.ok) {
        showMessage("success", result.message);
        signupForm.reset();
        previewDiv.classList.add("hidden");
        await fetchActivities();
      } else {
        showMessage("error", result.detail || "An error occurred");
      }

      // Hide message after 5 seconds
      setTimeout(() => {
        messageDiv.classList.add("hidden");
      }, 5000);
    } catch (error) {
      showMessage("error", "Failed to submit registration. Please try again.");
      console.error("Error signing up:", error);
    } finally {
      isSubmitting = false;
      if (submitButton) {
        submitButton.disabled = false;
      }
    }
  });

  // Initialize app
  fetchActivities();
});
