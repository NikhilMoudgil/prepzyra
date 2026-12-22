import React, { useState } from "react";
import Sidebar from "../components/SideBar";
import "./Settings.css";

function Settings() {
  const [activeTab, setActiveTab] = useState("profile");

  const [profile, setProfile] = useState({
    name: "Student",
    email: "student@example.com",
    semester: "Semester 5",
    course: "Computer Science Engineering",
  });

  const [notifications, setNotifications] = useState({
    studyReminders: true,
    weeklyProgress: true,
    productUpdates: false,
  });

  const [appearance, setAppearance] = useState("light");

  const updateProfile = (e) => {
    const { name, value } = e.target;
    setProfile({ ...profile, [name]: value });
  };

  const toggleNotification = (name) => {
    setNotifications({
      ...notifications,
      [name]: !notifications[name],
    });
  };

  return (
    <div className="settings-layout">
    <aside>
      <Sidebar />
    </aside>
      <main className="settings-main">

        <div className="settings-header">
          <h1>Profile Settings</h1>
          <p>Manage your account and customize your Prepzyra experience.</p>
        </div>

        <div className="settings-container">

          <div className="settings-tabs">
            <button
              className={activeTab === "profile" ? "selected" : ""}
              onClick={() => setActiveTab("profile")}
            >
              Profile
            </button>

            <button
              className={activeTab === "account" ? "selected" : ""}
              onClick={() => setActiveTab("account")}
            >
              Account
            </button>

            <button
              className={activeTab === "notifications" ? "selected" : ""}
              onClick={() => setActiveTab("notifications")}
            >
              Notifications
            </button>

            <button
              className={activeTab === "appearance" ? "selected" : ""}
              onClick={() => setActiveTab("appearance")}
            >
              Appearance
            </button>

            <button
              className={activeTab === "study" ? "selected" : ""}
              onClick={() => setActiveTab("study")}
            >
              Study Preferences
            </button>
          </div>

          <div className="settings-content">

            {activeTab === "profile" && (
              <section>
                <h2>Profile Information</h2>
                <p className="settings-description">
                  Update your personal information.
                </p>

                <div className="profile-avatar">S</div>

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

                <button className="settings-save-btn"
                  onClick={() => alert("Profile saved locally!")}>
                  Save Changes
                </button>
              </section>
            )}

            {activeTab === "account" && (
              <section>
                <h2>Account Security</h2>
                <p className="settings-description">
                  Manage your password and account security.
                </p>

                <label>Current Password</label>
                <input type="password" placeholder="Enter current password" />

                <label>New Password</label>
                <input type="password" placeholder="Enter new password" />

                <label>Confirm New Password</label>
                <input type="password" placeholder="Confirm new password" />

                <button className="settings-save-btn"
                  onClick={() => alert("Password feature will be connected later.")}>
                  Update Password
                </button>
              </section>
            )}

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

            {activeTab === "appearance" && (
              <section>
                <h2>Appearance</h2>
                <p className="settings-description">
                  Customize how Prepzyra looks.
                </p>

                <label>Theme</label>

                <div className="theme-options">
                  <button
                    className={appearance === "light" ? "theme-selected" : ""}
                    onClick={() => setAppearance("light")}
                  >
                    ☀ Light
                  </button>

                  <button
                    className={appearance === "dark" ? "theme-selected" : ""}
                    onClick={() => setAppearance("dark")}
                  >
                    ☾ Dark
                  </button>
                </div>

                <p className="settings-note">
                  Theme selection is currently stored only in this page.
                  We'll connect it to the entire application later.
                </p>
              </section>
            )}

            {activeTab === "study" && (
              <section>
                <h2>Study Preferences</h2>
                <p className="settings-description">
                  Customize your AI learning experience.
                </p>

                <label>Default Answer Format</label>
                <select defaultValue="Detailed Answer">
                  <option>Simple Explanation</option>
                  <option>2-Mark Answer</option>
                  <option>5-Mark Answer</option>
                  <option>10-Mark Answer</option>
                  <option>Detailed Answer</option>
                </select>

                <label>Preferred Learning Style</label>
                <select defaultValue="Step-by-step">
                  <option>Step-by-step</option>
                  <option>Short Notes</option>
                  <option>Examples Based</option>
                  <option>Visual Explanation</option>
                </select>

                <button
                  className="settings-save-btn"
                  onClick={() => alert("Study preferences saved locally!")}
                >
                  Save Preferences
                </button>
              </section>
            )}

          </div>
        </div>
      </main>
    </div>
  );
}

export default Settings;
