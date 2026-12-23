import {
  GraduationCap,
  LayoutDashboard,
  BookOpen,
  Upload,
  Brain,
  BarChart3,
  CalendarDays,
  Settings,
  Bell,
  Search,
  FileText,
  ArrowUpRight,
  Plus,
  Clock,
  Target
} from "lucide-react";

import "./Dashboard.css";
import Sidebar from "../components/SideBar";
import Subjects from "./MySubjects";
import { getUser, clearSession } from "../lib/auth";

function Dashboard() {
  const subjects = [
    { name: "Data Structures", code: "CS301", progress: 75, color: "purple" },
    { name: "Operating Systems", code: "CS302", progress: 55, color: "blue" },
    { name: "Database Management", code: "CS303", progress: 40, color: "pink" }
  ];
  const user = getUser();
  const userName = user?.name || "Student";

  return (
    <div className="dashboard-layout">

      {/* Sidebar */}
      <aside className="">
        <Sidebar />
  
      </aside>
      

      {/* Main Content */}
      <main className="dashboard-main">

        <header className="dashboard-header">
          <div>
            <h2>Dashboard</h2>
            <p>Here's an overview of your semester preparation.</p>
          </div>

          
        </header>

        {/* Welcome */}
        <section className="welcome-banner">
          <div>
            <span className="welcome-tag">YOUR LEARNING SPACE</span>
            <h1>Welcome back, {userName}! 👋</h1>
            <p>Stay consistent, keep learning, and make this semester count.</p>
          </div>
          <div className="welcome-icon">
            <GraduationCap size={75} />
          </div>
        </section>

        {/* Statistics */}
        <section className="dashboard-stats">
          <div className="dashboard-stat-card">
            <div className="stat-icon purple-bg"><BookOpen /></div>
            <div>
              <span>Total Subjects</span>
              <h2>05</h2>
              <small>Added this semester</small>
            </div>
          </div>

          <div className="dashboard-stat-card">
            <div className="stat-icon blue-bg"><FileText /></div>
            <div>
              <span>Study Materials</span>
              <h2>12</h2>
              <small>PDFs and documents</small>
            </div>
          </div>

          <div className="dashboard-stat-card">
            <div className="stat-icon pink-bg"><Target /></div>
            <div>
              <span>Topics Covered</span>
              <h2>28</h2>
              <small>Across all subjects</small>
            </div>
          </div>

          <div className="dashboard-stat-card">
            <div className="stat-icon orange-bg"><Clock /></div>
            <div>
              <span>Study Hours</span>
              <h2>16h</h2>
              <small>This week</small>
            </div>
          </div>
        </section>

        {/* Main Grid */}
        <section className="dashboard-content-grid">

          <div className="dashboard-panel subjects-panel">
            <div className="panel-heading">
              <div>
                <h3>My Subjects</h3>
                <p>Track your preparation progress</p>
              </div>
              <a  href = "/subjects"className="text-action">View all <ArrowUpRight size={16} /></a>
            </div>

            <div className="subject-list">
              {subjects.map((subject) => (
                <div className="subject-item" key={subject.code}>
                  <div className={`subject-icon ${subject.color}`}>
                    <BookOpen size={21} />
                  </div>

                  <div className="subject-details">
                    <div className="subject-title">
                      <div>
                        <strong>{subject.name}</strong>
                        <small>{subject.code}</small>
                      </div>
                      <span>{subject.progress}%</span>
                    </div>

                    <div className="progress-track">
                      <div
                        className={`progress-fill ${subject.color}`}
                        style={{ width: `${subject.progress}%` }}
                      />
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>

          <div className="dashboard-panel quick-actions-panel">
            <div className="panel-heading">
              <div>
                <h3>Quick Actions</h3>
                <p>What would you like to do?</p>
              </div>
            </div>

            <div className="quick-actions">
              <a href="/upload">
                <div className="quick-icon purple-bg"><Upload /></div>
                <span>Upload Materials</span>
                <ArrowUpRight size={17} />
              </a>

              <a href="/ai-assistant">
                <div className="quick-icon blue-bg"><Brain /></div>
                <span>Ask AI Assistant</span>
                <ArrowUpRight size={17} />
              </a>

              <a href="/pyq-analysis">
                <div className="quick-icon pink-bg"><BarChart3 /></div>
                <span>Analyze PYQs</span>
                <ArrowUpRight size={17} />
              </a>

              <a href="/study-plan">
                <div className="quick-icon orange-bg"><CalendarDays /></div>
                <span>View Study Plan</span>
                <ArrowUpRight size={17} />
              </a>
            </div>
          </div>

        </section>

        {/* Recent Activity */}
        <section className="dashboard-panel recent-panel">
          <div className="panel-heading">
            <div>
              <h3>Recent Activity</h3>
              <p>Your latest learning activities</p>
            </div>
          </div>

          <div className="empty-activity">
            <div className="empty-icon"><FileText size={30} /></div>
            <h3>No recent activity yet</h3>
            <p>Upload your first study material to get started with Prepzyra.</p>
            <a href="/upload" className="dashboard-primary-btn">
              <Plus size={17} /> Upload Material
            </a>
          </div>
        </section>

      </main>
    </div>
  );
}

export default Dashboard;
