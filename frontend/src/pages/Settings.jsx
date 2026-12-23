
import React, { useEffect, useState } from "react";
import Sidebar from "../components/SideBar";
import "./Settings.css";
import { getUser } from "../lib/auth";

const readSaved = (key, fallback) => {
  try {
    const saved = localStorage.getItem(key);
    return saved ? { ...fallback, ...JSON.parse(saved) } : fallback;
  } catch {
    return fallback;
  }
};

function Settings() {
  const user = getUser();
  const userName = user?.name || "Student";

  const [activeTab, setActiveTab] = useState("profile");
  const [message, setMessage] = useState("");

  // Profile
  const [profile, setProfile] = useState(() =>
    readSaved("prepzyra_profile", {
      name: userName,
      email: user?.email || "",
      semester: "Semester 5",
      course: "Computer Science Engineering",
    })
  );

  // Notifications
  const [notifications, setNotifications] = useState(() =>
    readSaved("prepzyra_notifications", {
      studyReminders: true,
      weeklyProgress: true,
      productUpdates: false,
    })
  );

  // Appearance
  const [appearance, setAppearance] = useState(
    () => localStorage.getItem("prepzyra_appearance") || "light"
  );

  // Study preferences
  const [studyPreferences, setStudyPreferences] = useState(() =>
    readSaved("prepzyra_study_preferences", {
      answerFormat: "Detailed Answer",
      learningStyle: "Step-by-step",
    })
  );

  // Password fields
  const [passwords, setPasswords] = useState({
    current: "",
    newPassword: "",
    confirm: "",
  });

  // Save preferences whenever they change
  useEffect(() => {
    localStorage.setItem(
      "prepzyra_notifications",
      JSON.stringify(notifications)
    );
  }, [notifications]);

  useEffect(() => {
    localStorage.setItem("prepzyra_appearance", appearance);
  }, [appearance]);

  useEffect(() => {
    localStorage.setItem(
      "prepzyra_study_preferences",
      JSON.stringify(studyPreferences)
    );
  }, [studyPreferences]);

  useEffect(() => {
    document.documentElement.dataset.theme = appearance;
  }, [appearance]);

  const updateProfile = (e) => {
    const { name, value } = e.target;

    setProfile((previous) => ({
      ...previous,
      [name]: value,
    }));
  };

  const saveProfile = () => {
    if (!profile.name.trim()) {
      setMessage("Please enter your full name.");
      return;
    }

    if (!profile.email.trim()) {
      setMessage("Please enter your email address.");
      return;
    }

    localStorage.setItem("prepzyra_profile", JSON.stringify(profile));
    setMessage("Profile saved successfully!");
  };

  const toggleNotification = (name) => {
    setNotifications((previous) => ({
      ...previous,
      [name]: !previous[name],
    }));
  };

  const updateStudyPreference = (e) => {
    const { name, value } = e.target;

    setStudyPreferences((previous) => ({
      ...previous,
      [name]: value,
    }));
  };

  const handlePasswordUpdate = (e) => {
    e.preventDefault();

    if (!passwords.current || !passwords.newPassword || !passwords.confirm) {
      setMessage("Please fill in all password fields.");
      return;
    }

    if (passwords.newPassword.length < 8) {
      setMessage("New password must contain at least 8 characters.");
      return;
    }

    if (passwords.newPassword !== passwords.confirm) {
      setMessage("New password and confirmation do not match.");
      return;
    }

    setMessage(
      "Password changes are not connected to the backend yet. No password was changed."
    );
  };

  const userInitial = (profile.name || "S").charAt(0).toUpperCase();

  return (
    <div className={`settings-layout ${appearance === "dark" ? "settings-dark" : ""}`}>
      <aside>
        <Sidebar />
      </aside>

      <main className="settings-main">
        <div className="settings-header">
          <h1>Settings</h1>
          <p>Manage your account and customize your Prepzyra experience.</p>
        </div>

        <div className="settings-container">
          <div className="settings-tabs">
            {[
              ["profile", "Profile"],
              ["account", "Account"],
              ["notifications", "Notifications"],
              ["study", "Study Preferences"],
            ].map(([key, label]) => (
              <button
                key={key}
                className={activeTab === key ? "selected" : ""}
                onClick={() => {
                  setActiveTab(key);
                  setMessage("");
                }}
              >
                {label}
              </button>
            ))}
          </div>

          <div className="settings-content">
            {message && (
              <p className="settings-message" role="status">
                {message}
              </p>
            )}

            {/* PROFILE */}
            {activeTab === "profile" && (
              <section>
                <h2>Profile Information</h2>
                <p className="settings-description">
                  Update your personal information.
                </p>

                <div className="profile-avatar">{userInitial}</div>

                <label>Full Name</label>
                <input
                  name="name"
                  value={profile.name}
                  onChange={updateProfile}
                />

                <label>Email Address</label>
                <input
                  name="email"
                  type="email"
                  value={profile.email}
                  onChange={updateProfile}
                />

                <label>Course</label>
                <input
                  name="course"
                  value={profile.course}
                  onChange={updateProfile}
                />

                <label>Current Semester</label>
                <select
                  name="semester"
                  value={profile.semester}
                  onChange={updateProfile}
                >
                  {[1, 2, 3, 4, 5, 6, 7, 8].map((num) => (
                    <option key={num}>Semester {num}</option>
                  ))}
                </select>

                <button
                  className="settings-save-btn"
                  onClick={saveProfile}
                >
                  Save Changes
                </button>
              </section>
            )}

            {/* ACCOUNT */}
            {activeTab === "account" && (
              <section>
                <h2>Account Security</h2>
                <p className="settings-description">
                  Manage your password and account security.
                </p>

                <form onSubmit={handlePasswordUpdate}>
                  <label>Current Password</label>
                  <input
                    type="password"
                    value={passwords.current}
                    onChange={(e) =>
                      setPasswords({ ...passwords, current: e.target.value })
                    }
                    placeholder="Enter current password"
                  />

                  <label>New Password</label>
                  <input
                    type="password"
                    value={passwords.newPassword}
                    onChange={(e) =>
                      setPasswords({ ...passwords, newPassword: e.target.value })
                    }
                    placeholder="Enter new password"
                  />

                  <label>Confirm New Password</label>
                  <input
                    type="password"
                    value={passwords.confirm}
                    onChange={(e) =>
                      setPasswords({ ...passwords, confirm: e.target.value })
                    }
                    placeholder="Confirm new password"
                  />

                  <button className="settings-save-btn" type="submit">
                    Validate Password
                  </button>
                </form>

                <p className="settings-note">
                  Password updates will be enabled after connecting the
                  password-change API to FastAPI.
                </p>
              </section>
            )}

            {/* NOTIFICATIONS */}
            {activeTab === "notifications" && (
              <section>
                <h2>Notifications</h2>
                <p className="settings-description">
                  Choose which notifications you want to receive.
                </p>

                {[
                  ["studyReminders", "Study Reminders", "Get reminders about your study schedule."],
                  ["weeklyProgress", "Weekly Progress", "Receive weekly study progress summaries."],
                  ["productUpdates", "Product Updates", "Get updates about new Prepzyra features."],
                ].map(([key, title, description]) => (
                  <div className="notification-row" key={key}>
                    <div>
                      <strong>{title}</strong>
                      <p>{description}</p>
                    </div>

                    <input
                      type="checkbox"
                      checked={notifications[key]}
                      onChange={() => toggleNotification(key)}
                    />
                  </div>
                ))}
              </section>
            )}

            
               

            {/* STUDY PREFERENCES */}
            {activeTab === "study" && (
              <section>
                <h2>Study Preferences</h2>
                <p className="settings-description">
                  Customize your AI learning experience.
                </p>

                <label>Default Answer Format</label>
                <select
                  name="answerFormat"
                  value={studyPreferences.answerFormat}
                  onChange={updateStudyPreference}
                >
                  <option>Simple Explanation</option>
                  <option>2-Mark Answer</option>
                  <option>5-Mark Answer</option>
                  <option>10-Mark Answer</option>
                  <option>Detailed Answer</option>
                </select>

                <label>Preferred Learning Style</label>
                <select
                  name="learningStyle"
                  value={studyPreferences.learningStyle}
                  onChange={updateStudyPreference}
                >
                  <option>Step-by-step</option>
                  <option>Short Notes</option>
                  <option>Examples Based</option>
                  <option>Visual Explanation</option>
                </select>

                <p className="settings-note">
                  Your study preferences are saved automatically.
                </p>
              </section>
            )}
          </div>
        </div>
      </main>
    </div>
  );
}

export default Settings;
